#!/usr/bin/env python3
"""Find the five biggest wastes in your AI agent spend and what each one costs. Reads only, prints counts only.

  python3 quick_spend.py                             your Claude Code logs, last 30 days
  python3 quick_spend.py --logs DIR --days 7         another folder or period
  python3 quick_spend.py --csv usage.csv             a usage export with one row per model, day or key

It weighs every token by its price, because a token read from the cache can cost 1/20 of a fresh one or less. Ranking by raw
tokens points at the wrong waste. Dollars are list price from prices.json (dated), not your bill.
It never prints message text, commands or tool output: only counts, tool names, model names and file names without
their folder. It never writes a file.
Limits: tool output is estimated at 4 characters per token and pictures in it are not counted. It cannot see what a
run was for, so it does not know which work was needed. Logs older than your tool's clean-up are gone.
Exit codes: 0 report printed, 2 nothing could be read. Python 3.9 or newer, standard library only.
"""
import argparse
import csv
import io
import json
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
LINES = (100_000, 150_000, 200_000, 300_000, 400_000)
BIG_RESULT = 5_000      # tokens; a rule of thumb
KEEP_RESULT = 1_000     # what a trimmed result keeps
MISS = 20_000           # tokens rewritten before a cache miss is worth a line
WRITE_TOOLS = {"Edit", "Write", "MultiEdit", "NotebookEdit"}
DEAR = ("fable", "mythos", "opus")


def model_key(name):
    """claude-opus-5-6-20261001 -> opus-5.6. An unknown name comes back cleaned, so it can be reported."""
    m = re.search(r"(fable|mythos|opus|sonnet|haiku)[-_ .]?(\d{1,2})(?:[-_.](\d{1,2}))?(?!\d)", str(name or "").lower())
    if m:
        return f"{m[1]}-{m[2]}" + (f".{m[3]}" if m[3] else "")
    return re.sub(r"[^A-Za-z0-9._:-]", "?", str(name or "unknown"))[:40]


def load_prices(path):
    data = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    models = data.get("models") if isinstance(data, dict) else None
    if not isinstance(models, dict) or not models:
        raise ValueError("the price file has no \"models\"")
    for name, row in models.items():
        for k in ("input", "write_5m", "write_1h", "read", "output"):
            if not isinstance(row, dict) or isinstance(row.get(k), bool) or not isinstance(row.get(k), (int, float)):
                raise ValueError(f"the price file has no number for {name}: {k}")
    return data


def price_row(prices, model, ctx):
    row = prices["models"].get(model)
    return row["over_100k"] if row and ctx > 100_000 and "over_100k" in row else row


class Call:
    __slots__ = ("ts", "model", "new", "w5", "w1", "read", "out", "mult", "ctx", "price")

    def __init__(self, ts, model, usage, prices):
        n = lambda v: int(v) if isinstance(v, (int, float)) and v > 0 else 0  # noqa: E731
        self.ts, self.model = ts, model
        self.new, self.read, self.out = n(usage.get("input_tokens")), n(usage.get("cache_read_input_tokens")), n(usage.get("output_tokens"))
        write = n(usage.get("cache_creation_input_tokens"))
        split = usage.get("cache_creation") if isinstance(usage.get("cache_creation"), dict) else {}
        self.w1 = min(write, n(split.get("ephemeral_1h_input_tokens")))
        self.w5 = write - self.w1
        self.ctx = self.new + write + self.read
        self.mult = (2.0 if usage.get("speed") == "fast" else 1.0) * (1.1 if usage.get("inference_geo") == "us" else 1.0)
        self.price = price_row(prices, model, self.ctx)

    def parts(self, price=None):
        p = price or self.price
        if not p:
            return (0.0, 0.0, 0.0, 0.0)
        m = self.mult / 1e6
        return (self.new * p["input"] * m, (self.w5 * p["write_5m"] + self.w1 * p["write_1h"]) * m,
                self.read * p["read"] * m, self.out * p["output"] * m)

    def write_price(self):
        return self.price["write_1h"] if self.w1 else self.price["write_5m"]


class Run:
    def __init__(self, sub):
        self.calls, self.sub, self.edits = [], sub, 0
        self.results = []    # (index of the first call that carries it, tool, tokens, file or None)
        self.compacted = []  # index of the first call after each compaction
        self.touched = defaultdict(list)


def text_len(content):
    if isinstance(content, str):
        return len(content)
    if isinstance(content, list):
        return sum(len(b.get("text", "")) if isinstance(b, dict) and isinstance(b.get("text"), str) else 0 for b in content)
    return 0


def parse_ts(v):
    try:
        t = datetime.fromisoformat(str(v).replace("Z", "+00:00"))
    except ValueError:
        return None
    return t if t.tzinfo else t.replace(tzinfo=timezone.utc)


def read_logs(root, since, prices, until=None):
    """All runs, one per file. A request is counted once, with its last usage line, also when a resume copied it."""
    stats, runs, owner = Counter(), [], {}
    for path in sorted(Path(root).rglob("*.jsonl")):
        try:
            if since and path.stat().st_mtime < since.timestamp():  # a file last written before the period cannot hold a call from it
                stats["older files not opened"] += 1
                continue
            lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            stats["files not readable"] += 1
            continue
        stats["files"] += 1
        run, tools, index = Run("subagents" in path.parts), {}, {}
        for raw in lines:
            if not raw.strip():
                continue
            try:
                ev = json.loads(raw)
            except ValueError:
                stats["lines that are not JSON"] += 1
                continue
            if not isinstance(ev, dict):
                continue
            if ev.get("subtype") == "compact_boundary":
                run.compacted.append(len(run.calls))
                continue
            msg = ev.get("message")
            if not isinstance(msg, dict) or ev.get("type") not in ("assistant", "user"):
                continue
            run.sub = run.sub or bool(ev.get("isSidechain"))
            blocks = [b for b in msg.get("content") if isinstance(b, dict)] if isinstance(msg.get("content"), list) else []
            for b in blocks:
                if b.get("type") == "tool_use":
                    inp = b.get("input") if isinstance(b.get("input"), dict) else {}
                    whole = b.get("name") == "Read" and "offset" not in inp and "limit" not in inp
                    tools[b.get("id")] = (str(b.get("name")), inp.get("file_path") if whole else None)
                    if b.get("name") in WRITE_TOOLS:
                        run.edits += 1
                        run.touched[str(inp.get("file_path") or inp.get("notebook_path"))].append(len(run.calls))
                elif b.get("type") == "tool_result":
                    name, file = tools.get(b.get("tool_use_id"), ("unknown tool", None))
                    run.results.append((len(run.calls), name, text_len(b.get("content")) // 4, file))
            usage = msg.get("usage")
            if ev["type"] != "assistant" or not isinstance(usage, dict):
                continue
            key = ev.get("requestId") or msg.get("id")
            if key and key in index:
                old = run.calls[index[key]]
                run.calls[index[key]] = Call(old.ts, old.model, usage, prices)
                continue
            if key and key in owner:
                stats["copied calls left out"] += 1
                continue
            ts = parse_ts(ev.get("timestamp"))
            if since and ts and ts < since:
                stats["calls before the period"] += 1
                continue
            if until and ts and ts > until:
                stats["calls after the period"] += 1
                continue
            call = Call(ts, model_key(msg.get("model")), usage, prices)
            if not call.ctx and not call.out:
                continue
            if key:
                index[key], owner[key] = len(run.calls), path
            run.calls.append(call)
        if run.calls:
            runs.append(run)
    return runs, stats


def later_reads(run, i):
    """How many calls after call i still carry what entered at call i."""
    end = next((c for c in run.compacted if c > i), len(run.calls))
    return max(0, end - i - 1)


def carry_cost(run, i, tokens):
    if i >= len(run.calls) or not run.calls[i].price:
        return 0.0
    c = run.calls[i]
    return tokens * (c.write_price() + later_reads(run, i) * c.price["read"]) * c.mult / 1e6


def find_misses(runs):
    out = defaultdict(lambda: [0, 0, 0.0])
    for r in runs:
        for i in range(1, len(r.calls)):
            a, b = r.calls[i - 1], r.calls[i]
            lost = min(a.ctx, b.ctx) - b.read
            if i in r.compacted or not b.price or lost < MISS or b.ctx < 0.7 * a.ctx:
                continue
            gap = (b.ts - a.ts).total_seconds() / 60 if a.ts and b.ts else 0
            life = 60 if a.w1 or b.w1 else 5
            why = "a break longer than the cache lives" if gap > life else "a model switch" if a.model != b.model else "a change inside the session (effort, tools or an upgrade)"
            paid = b.write_price() if b.w1 + b.w5 else b.price["input"]
            row = out[why]
            row[0], row[1], row[2] = row[0] + 1, row[1] + lost, row[2] + lost * (paid - b.price["read"]) * b.mult / 1e6
    return out


def simulate(runs, line, handoff):
    """Replay every run as if it had started again at `line` tokens. Net dollars, restarts, runs touched."""
    net, restarts, touched = 0.0, 0, 0
    for r in runs:
        if not r.calls[0].price:
            continue
        load, off, hit = r.calls[0].ctx + handoff, 0, False
        if load > 0.7 * line:
            continue
        for i, c in enumerate(r.calls):
            if i in r.compacted:
                off = 0
            if not c.price:
                continue
            if c.ctx - off > line and i < len(r.calls) - 1:
                off, hit, restarts = c.ctx - load, True, restarts + 1
                net -= load * (c.write_price() - c.price["read"]) * c.mult / 1e6
            net += min(off, c.read) * c.price["read"] * c.mult / 1e6
        touched += hit
    return net, restarts, touched


def fmt(n):
    return f"{n / 1e6:.1f}M" if n >= 1e6 else f"{n / 1e3:.0f}k" if n >= 1000 else str(int(n))


def money(x):
    return f"${x:,.2f}" if x >= 0.005 else "under $0.01"


def wastes(runs, prices, handoff):
    found = []
    misses = find_misses(runs)
    if misses:
        n, lost, usd = (sum(v[k] for v in misses.values()) for k in range(3))
        why = "; ".join(f"{v[0]} after {k}" for k, v in sorted(misses.items(), key=lambda x: -x[1][2]))
        found.append((usd, "The cache went cold", f"{n} times the whole session was paid for again, {fmt(lost)} tokens ({why})",
                      "Before a break: /clear, or save a short hand-over and start fresh. Pick model and effort at the start. Paying by API key with breaks of 5 to 60 minutes: set promptCacheTtl to 1h."))
    best = max(((*simulate(runs, l, handoff), l) for l in LINES), key=lambda x: x[0])
    if best[0] > 0:
        found.append((best[0], "Sessions that run too long", f"starting again at {fmt(best[3])} tokens would have paid best: {best[1]} restarts in {best[2]} runs, each charged its starting load plus {fmt(handoff)} for the hand-over",
                      f"Set the warning line at {fmt(best[3])}. At the line: save state in a file, /clear, go on from the file."))
    usd, n = 0.0, 0
    for r in runs:
        if r.sub and not r.edits and all(c.model.startswith(DEAR) and c.price for c in r.calls):
            alt = {c.model: prices["models"].get("sonnet-" + c.model.split("-")[1]) or prices["models"].get("sonnet-5.6") for c in r.calls}
            usd += sum(sum(c.parts()) - sum(c.parts(alt[c.model])) for c in r.calls if alt[c.model])
            n += 1
    if usd > 0:
        found.append((usd, "Big model on read-only helpers", f"{n} helper runs on a top model changed no file",
                      "Give search and summary helpers a smaller model (model: sonnet or haiku in the subagent file). Check first: run 10 old tasks on both and compare the answers. Keep the big model where one is worse."))
    usd, per = 0.0, defaultdict(lambda: [0, 0, 0.0])
    for r in runs:
        for i, tool, tok, _ in r.results:
            if tok > BIG_RESULT:
                cost = carry_cost(r, i, tok - KEEP_RESULT)
                row = per[model_free(tool)]
                row[0], row[1], row[2] = row[0] + 1, row[1] + tok, row[2] + cost
                usd += cost
    if usd > 0:
        top = sorted(per.items(), key=lambda x: -x[1][2])[:3]
        found.append((usd, "Large tool output", "over 5k tokens each and carried by every later call: " + ", ".join(f"{t} {v[0]} times, {fmt(v[1])} tokens" for t, v in top),
                      "Ask for the last 100 lines, a count or a filter. For test runs use a hook that trims the output. Send long reading to a helper that returns a summary."))
    usd, names = 0.0, Counter()
    for r in runs:
        seen = {}
        for i, _, tok, file in r.results:
            if not file:
                continue
            if file in seen and not any(seen[file] <= e <= i for e in r.touched[file]) and not any(seen[file] < c <= i for c in r.compacted):
                usd += carry_cost(r, i, tok)
                names[re.sub(r"[^\w .-]", "?", re.split(r"[\\/]", file)[-1])[:40]] += 1
            seen[file] = i
    if usd > 0:
        found.append((usd, "The same file read twice in one session", ", ".join(f"{f} {n} extra" for f, n in names.most_common(3)),
                      "Tell the agent to read a part (offset and limit) or to search. Put the facts it keeps looking up in one short page."))
    return sorted(found, key=lambda x: -x[0])


def model_free(tool):
    return re.sub(r"[^A-Za-z0-9_.-]", "?", tool)[:48]


def print_split(rows, total):
    tokens = sum(t for _, t, _ in rows) or 1
    print(f"  {'':22}{'tokens':>9}{'of tokens':>11}{'of cost':>9}")
    for name, tok, usd in rows:
        print(f"  {name:22}{fmt(tok):>9}{tok / tokens:>11.0%}{(usd / total if total else 0):>9.0%}")


def print_wastes(found, total, floor):
    shown = [f for f in found[:5] if f[0] >= floor]
    print("\nBIGGEST WASTES (they overlap: do not add them up)" if shown else "\nNo waste above the reporting line was found.")
    for i, (usd, name, fact, fix) in enumerate(shown, 1):
        share = f", {usd / total:.0%} of the total" if total else ""
        print(f"{i}. {name}: about {money(usd)}{share}\n   Seen: {fact}\n   Do: {fix}")
    small = [f[1] for f in found if f not in shown]
    if small:
        print("Smaller: " + ", ".join(small))


def logs_report(a, prices):
    root = Path(a.logs).expanduser()
    if not root.is_dir():
        print(f"quick_spend: no folder {root}. Give the folder of .jsonl session logs with --logs", file=sys.stderr)
        return 2
    now = parse_ts(a.today + "T23:59:59") if a.today else datetime.now(timezone.utc)
    if now is None:
        print("quick_spend: --today must look like 2026-12-31", file=sys.stderr)
        return 2
    runs, stats = read_logs(root, now - timedelta(days=a.days) if a.days else None, prices, now if a.today else None)
    calls = [c for r in runs for c in r.calls]
    skipped = ", ".join(f"{v} {k}" for k, v in stats.items() if k != "files") or "nothing"
    if not calls:
        print(f"quick_spend: nothing to report. {stats['files']} files read, no model call in the last {a.days} days. Skipped: {skipped}", file=sys.stderr)
        return 2
    days = sorted(c.ts.date().isoformat() for c in calls if c.ts)
    print(f"READ {stats['files']} files, {len(runs)} runs, {len(calls)} calls" + (f", {days[0]} to {days[-1]}" if days else "") + f". Skipped: {skipped}")
    unpriced = Counter(c.model for c in calls if not c.price)
    if unpriced:
        print("NO PRICE for " + ", ".join(f"{m} ({n} calls)" for m, n in unpriced.items()) + ": counted in tokens, missing in every dollar figure")
    parts = [c.parts() for c in calls]
    total = sum(map(sum, parts))
    print(f"WORTH ABOUT {money(total)} at list price of {prices.get('read_date', 'unknown date')}. This is not your bill: a plan, credits or a discount changes it")
    toks = (sum(c.new for c in calls), sum(c.w5 + c.w1 for c in calls), sum(c.read for c in calls), sum(c.out for c in calls))
    print_split([(n, t, sum(p[k] for p in parts)) for k, (n, t) in enumerate(zip(("fresh input", "written to the cache", "read from the cache", "output"), toks))], total)
    if total:
        print_wastes(wastes(runs, prices, a.handoff), total, total * 0.01)
    print("\nNOT SEEN: work outside these logs, pictures and whether a run was needed. Savings are what the logs show after the fact, so treat them as the most you could save.")
    return 0


HEADS = {
    "model": ("model", "modelname", "modelid", "modelversion"),
    "new": ("uncachedinputtokens", "inputuncachedtokens", "usageinputtokensnocache", "inputtokensnocache", "freshinput", "input", "inputtokens", "prompttokens"),
    "w5": ("usageinputtokenscachewrite5m", "cachewrite5m", "ephemeral5minputtokens", "cachecreationephemeral5minputtokens", "cachewrite", "cachewritetokens", "cachecreationinputtokens"),
    "w1": ("usageinputtokenscachewrite1h", "cachewrite1h", "ephemeral1hinputtokens", "cachecreationephemeral1hinputtokens"),
    "read": ("cacheread", "cachereadtokens", "cachereadinputtokens", "usageinputtokenscacheread", "cachedinputtokens", "inputcachedtokens"),
    "out": ("output", "outputtokens", "usageoutputtokens", "completiontokens"),
}


def number(text):
    """1,234.50 and 12.5k and an empty cell are read. Anything else is None, so it can be reported."""
    s = re.sub(r"[\s_$€£₹]", "", text or "")
    if s in ("", "-"):
        return 0
    m = re.fullmatch(r"(\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?)([kKmM]?)", s)
    if not m:
        return None
    v = float(m[1].replace(",", "")) * {"": 1, "k": 1e3, "m": 1e6}[m[2].lower()]
    return int(v) if v == int(v) else None


def csv_report(a, prices):
    try:
        raw = Path(a.csv).read_bytes()
    except OSError as e:
        print(f"quick_spend: cannot read {a.csv}: {e.strerror}", file=sys.stderr)
        return 2
    text = raw.decode("utf-16" if raw[:2] in (b"\xff\xfe", b"\xfe\xff") else "utf-8-sig", errors="replace")
    first = text.splitlines()[0] if text.strip() else ""
    try:
        rows = list(csv.reader(io.StringIO(text), delimiter=";" if first.count(";") > first.count(",") else "\t" if "\t" in first else ","))
    except csv.Error as e:
        print(f"quick_spend: cannot read {a.csv}: {e}", file=sys.stderr)
        return 2
    head = [re.sub(r"[^a-z0-9]", "", h.lower()) for h in rows[0]] if rows else []
    col = {k: next((head.index(n) for n in names if n in head), None) for k, names in HEADS.items()}
    missing = [k for k, label in (("model", "model"), ("new", "input tokens"), ("out", "output tokens")) if col[k] is None]
    if missing:
        words = {"model": "model", "new": "input tokens", "out": "output tokens"}
        print("quick_spend: the file has no column for " + " or ".join(words[m] for m in missing) + f". Columns found: {', '.join(rows[0]) if rows else 'none'}", file=sys.stderr)
        return 2
    both = {head[i] for i in (col["new"], col["read"]) if i is not None}
    if col["read"] is not None and ("prompttokens" in both or both & {"input", "inputtokens"} and both & {"inputcachedtokens", "cachedinputtokens"}):
        print(f"quick_spend: next to {rows[0][col['read']]}, {rows[0][col['new']]} usually holds the cached tokens too. Rename the column with only the uncached part to uncached_input_tokens", file=sys.stderr)
        return 2
    per, bad, used = defaultdict(Counter), [], 0
    for n, row in enumerate(rows[1:], 2):
        if not any(c.strip() for c in row):
            continue
        vals = {k: number(row[i]) if i < len(row) else None for k, i in col.items() if k != "model" and i is not None}
        if col["model"] >= len(row) or not row[col["model"]].strip() or None in vals.values():
            bad.append(n)
            continue
        if col["w1"] is not None and col["w5"] is not None and head[col["w5"]] == "cachecreationinputtokens":
            vals["w5"] = max(0, vals["w5"] - vals["w1"])  # this column is the sum of both kinds
        used += 1
        per[model_key(row[col["model"]])].update(vals)
    note = f"Rows left out because a number or the model could not be read: {', '.join(map(str, bad[:10]))}" + (" and more" if len(bad) > 10 else "") if bad else "No row left out"
    if not used:
        print(f"quick_spend: no usable row in {a.csv}. {note}", file=sys.stderr)
        return 2
    print(f"READ {used} rows, {len(per)} models. {note}")
    unknown = [re.sub(r"[^\w .:-]", "?", rows[0][i])[:48] for i, h in enumerate(head) if "cach" in h and not any(h in names for names in HEADS.values())]
    if unknown:
        print("NOT COUNTED, a cache column this script does not know: " + ", ".join(unknown))
    if col["read"] is None:
        print("NO CACHE COLUMN: the input is taken as uncached, so the cache lines below may be too high")
    spend, total, sums = {}, 0.0, [0, 0, 0, 0]
    usd = [0.0] * 4
    for m, c in per.items():
        p = prices["models"].get(m)
        if not p:
            print(f"NO PRICE for {m}: {fmt(sum(c.values()))} tokens are missing in every dollar figure. Add it to a copy of prices.json and pass --prices")
            continue
        parts = (c["new"] * p["input"] / 1e6, (c["w5"] * p["write_5m"] + c["w1"] * p["write_1h"]) / 1e6, c["read"] * p["read"] / 1e6, c["out"] * p["output"] / 1e6)
        if "over_100k" in p:
            print(f"LOW PRICE for {m}: a request with a prompt over 100,000 tokens costs {p['over_100k']['input'] / p['input']:g} times as much. The file does not show which were")
        spend[m] = sum(parts)
        for k, (t, d) in enumerate(zip((c["new"], c["w5"] + c["w1"], c["read"], c["out"]), parts)):
            sums[k] += t
            usd[k] += d
    total = sum(spend.values())
    if not total:
        print("No model in this file has a price, so there is nothing to rank.")
        return 0
    print(f"WORTH ABOUT {money(total)} at list price of {prices.get('read_date', 'unknown date')}. This is not your bill")
    print_split(list(zip(("fresh input", "written to the cache", "read from the cache", "output"), sums, usd)), total)
    found = []
    save, names = 0.0, []
    for m in spend:
        c, p = per[m], prices["models"][m]
        all_in = c["new"] + c["w5"] + c["w1"] + c["read"]
        if all_in and c["read"] / all_in < 0.5:
            save += 0.8 * c["new"] * (p["input"] - p["read"]) / 1e6
            names.append(f"{m} {c['read'] / all_in:.0%}")
    if save:
        found.append((save, "The start of the prompt is not cached", "share of input read from the cache: " + ", ".join(names) + ". The figure is a what-if: 80% of the fresh input is the same text every time",
                      "Put the fixed text first (instructions, examples, documents) and the changing part last, then mark the fixed part for caching. Look at one real request to see how much is the same."))
    dear = [m for m in spend if m.startswith(DEAR)]
    s = prices["models"].get("sonnet-5.6")
    if dear and s:
        gain = sum(spend[m] - (per[m]["new"] * s["input"] + per[m]["w5"] * s["write_5m"] + per[m]["w1"] * s["write_1h"] + per[m]["read"] * s["read"] + per[m]["out"] * s["output"]) / 1e6 for m in dear)
        if gain > 0:
            found.append((0.3 * gain, "Easy work on the big model", f"{sum(spend[m] for m in dear) / total:.0%} of the cost is on {', '.join(dear)}. The figure is a what-if: 30% of it moves to sonnet-5.6",
                          "Take 20 real requests of the simplest kind and run both models. Move that kind only when the small one is as good."))
    found.append((0.3 * total * 0.5, "Work that can wait pays full price", "the Batch API halves input and output prices. The figure is a what-if: 30% of the cost can wait",
                  "Move nightly jobs, back-fills and evaluations to the Batch API."))
    if usd[3] / total > 0.5:
        found.append((0.25 * usd[3], "Long answers", f"output is {usd[3] / total:.0%} of the cost. The figure is a what-if: answers get a quarter shorter",
                      "Ask for the fields you use and set a maximum length per kind of request. Lower the effort level on simple work."))
    print_wastes(sorted(found, key=lambda x: -x[0]), total, 0)
    print("\nNOT SEEN: single requests. A usage file shows totals only, so every saving here is a what-if, not a finding.")
    return 0


def main(argv=None):
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--logs", default="~/.claude/projects", help="folder of .jsonl session logs (searched with its subfolders)")
    ap.add_argument("--csv", help="a usage export instead of logs")
    ap.add_argument("--days", type=int, default=30, help="how many days back (0 = everything)")
    ap.add_argument("--today", help="YYYY-MM-DD, for a repeatable run")
    ap.add_argument("--handoff", type=int, default=10_000, help="tokens a hand-over costs at each restart")
    ap.add_argument("--prices", default=str(HERE / "prices.json"))
    a = ap.parse_args(argv)
    try:
        prices = load_prices(a.prices)
    except (OSError, ValueError) as e:
        print(f"quick_spend: price file: {e}", file=sys.stderr)
        return 2
    return csv_report(a, prices) if a.csv else logs_report(a, prices)


if __name__ == "__main__":
    sys.exit(main())
