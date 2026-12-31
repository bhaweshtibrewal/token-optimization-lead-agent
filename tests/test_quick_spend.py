import contextlib
import io
import json
import os
import pathlib
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills" / "token-optimization-lead-agent" / "scripts"))
import quick_spend as Q  # noqa: E402

PRICES = Q.load_prices(Q.HERE / "prices.json")


def run(*args):
    o, e = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(o), contextlib.redirect_stderr(e):
        code = Q.main(list(args))
    return code, o.getvalue(), e.getvalue()


def call(i, minute, new=10, w1=0, w5=0, read=0, out=100, model="claude-opus-5-6", content=(), **extra):
    return {"type": "assistant", "requestId": i, "timestamp": f"2026-09-01T{9 + minute // 60:02d}:{minute % 60:02d}:00Z",
            "message": {"model": model, "content": list(content), "usage": {
                "input_tokens": new, "cache_creation_input_tokens": w1 + w5, "cache_read_input_tokens": read, "output_tokens": out,
                "cache_creation": {"ephemeral_1h_input_tokens": w1, "ephemeral_5m_input_tokens": w5}, **extra}}}


def logs(files):
    d = tempfile.mkdtemp()
    for name, rows in files.items():
        p = pathlib.Path(d) / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("".join((r if isinstance(r, str) else json.dumps(r)) + "\n" for r in rows))
    return d


def csvfile(text, raw=None):
    p = pathlib.Path(tempfile.mkdtemp()) / "u.csv"
    p.write_bytes(raw if raw is not None else text.encode())
    return str(p)


def test_example_matches_the_worked_example():
    code, out, _ = run("--logs", str(ROOT / "examples" / "logs"), "--today", "2026-09-07")
    assert code == 0
    text = (ROOT / "skills/token-optimization-lead-agent/references/worked-example.md").read_text()
    for line in out.splitlines():
        if line.startswith(("READ", "WORTH", "1.", "2.", "3.", "4.", "  ")):
            assert line in text, line


def test_nothing_read_is_never_a_clean_report():
    assert run("--logs", "/no/such/folder")[0] == 2
    code, out, err = run("--logs", tempfile.mkdtemp())
    assert code == 2 and not out and "0 files read" in err
    code, out, err = run("--logs", logs({"a.jsonl": ["not json", "{}"]}), "--days", "0")
    assert code == 2 and "1 lines that are not JSON" in err


def test_cost_by_hand():
    d = logs({"a.jsonl": [call("1", 0, new=1_000_000, w1=1_000_000, w5=1_000_000, read=1_000_000, out=1_000_000)]})
    assert "WORTH ABOUT $37.20" in run("--logs", d, "--days", "0")[1]   # 4 + 8 + 5 + 0.20 + 20
    d = logs({"a.jsonl": [call("1", 0, new=1_000_000, speed="fast")]})
    assert "WORTH ABOUT $8.00" in run("--logs", d, "--days", "0")[1]    # fast mode is twice 4
    d = logs({"a.jsonl": [call("1", 0, new=1_000_000, out=0, model="claude-haiku-5-5")]})
    assert "WORTH ABOUT $0.50" in run("--logs", d, "--days", "0")[1]    # over 100,000 tokens


def test_partial_line_and_copied_session_count_once():
    a, b = call("1", 0, new=1000, out=2), call("1", 0, new=1000, out=900)
    runs, stats = Q.read_logs(logs({"a.jsonl": [a, b], "b.jsonl": [a, b, call("2", 5)]}), None, PRICES)
    calls = [c for r in runs for c in r.calls]
    assert [c.out for c in calls] == [900, 100] and stats["copied calls left out"] == 2


def test_cold_cache_reasons():
    rows = [call("1", 0, w1=100_000), call("2", 70, w1=101_000), call("3", 72, read=101_000, w1=1000),
            call("4", 74, w1=103_000, model="claude-sonnet-5-6"), call("5", 76, w1=104_000, model="claude-sonnet-5-6")]
    m = Q.find_misses(Q.read_logs(logs({"a.jsonl": rows}), None, PRICES)[0])
    assert sorted(v[0] for v in m.values()) == [1, 1, 1]
    row = m["a break longer than the cache lives"]
    assert row[1] == 100_010 and abs(row[2] - 100_010 * (8 - 0.2) / 1e6) < 1e-9


def test_compaction_is_not_a_miss_and_ends_the_carrying():
    rows = [call("1", 0, w1=200_000), {"type": "system", "subtype": "compact_boundary"}, call("2", 2, w1=160_000), call("3", 3, read=160_000)]
    run_ = Q.read_logs(logs({"a.jsonl": rows}), None, PRICES)[0][0]
    assert not Q.find_misses([run_]) and Q.later_reads(run_, 0) == 0


def test_restart_line_never_pays_on_short_runs():
    runs, _ = Q.read_logs(logs({"a.jsonl": [call(str(i), i, read=20_000 + i) for i in range(5)]}), None, PRICES)
    assert Q.simulate(runs, 100_000, 10_000) == (0.0, 0, 0)


def test_helper_that_edits_is_left_alone():
    use = [{"type": "tool_use", "id": "t", "name": "Edit", "input": {"file_path": "/x/a.py"}}]
    d = logs({"s/subagents/a.jsonl": [call("1", 0, new=900_000, content=use)]})
    assert "read-only helpers" not in run("--logs", d, "--days", "0")[1]
    d = logs({"s/subagents/a.jsonl": [call("1", 0, new=900_000)]})
    assert "read-only helpers" in run("--logs", d, "--days", "0")[1]


def test_no_text_or_folder_is_printed():
    use = [{"type": "tool_use", "id": "t", "name": "Read", "input": {"file_path": "/secret/client/plan.md"}}]
    res = {"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": "t", "content": "HIDDEN " * 9000}]}}
    use2 = [dict(use[0], id="u")]
    res2 = {"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": "u", "content": "HIDDEN " * 9000}]}}
    code, out, _ = run("--logs", logs({"a.jsonl": [call("1", 0, content=use), res, call("2", 1, content=use2), res2, call("3", 2)]}), "--days", "0")
    assert code == 0 and "plan.md 1 extra" in out and "HIDDEN" not in out and "client" not in out


def test_unknown_model_is_named():
    code, out, _ = run("--logs", logs({"a.jsonl": [call("1", 0, model="other-model-9"), call("2", 1)]}), "--days", "0")
    assert code == 0 and "NO PRICE for other-model-9 (1 calls)" in out


def test_csv_hard_inputs():
    assert run("--csv", csvfile(""))[0] == 2
    assert run("--csv", csvfile("model,input_tokens,output_tokens\n"))[0] == 2
    code, _, err = run("--csv", csvfile("model,tokens\na,1\n"))
    assert code == 2 and "input tokens or output tokens" in err and "tokens" in err
    code, out, _ = run("--csv", csvfile('Model,Input Tokens,Output Tokens\n"claude-opus-5-6","1,000,000",0\nclaude-opus-5-6,"1,234.50",0\nclaude-opus-5-6,2026-09-01,0\n'))
    assert code == 0 and "READ 1 rows" in out and "could not be read: 3, 4" in out and "WORTH ABOUT $4.00" in out
    code, out, _ = run("--csv", csvfile("", "model;input_tokens;output_tokens\nclaude-opus-5-6;1000000;0\n".encode("utf-16")))
    assert code == 0 and "$4.00" in out and "NO CACHE COLUMN" in out
    assert run("--csv", csvfile("model,prompt_tokens,cached_input_tokens,completion_tokens\nclaude-opus-5-6,1,1,1\n"))[0] == 2


def test_price_file_with_a_hole_is_refused():
    p = pathlib.Path(tempfile.mkdtemp()) / "p.json"
    p.write_text('{"models": {"opus-5.6": {"input": 4, "output": 20}}}')
    code, _, err = run("--logs", str(ROOT / "examples" / "logs"), "--prices", str(p))
    assert code == 2 and "write_5m" in err


def test_files_older_than_the_period_are_skipped_and_said():
    d = logs({"old.jsonl": [call("1", 0)], "new.jsonl": [call("2", 0)]})
    os.utime(pathlib.Path(d) / "old.jsonl", (1e9, 1e9))
    _, out, _ = run("--logs", d, "--days", "30", "--today", "2026-09-07")
    assert "READ 1 files" in out and "1 older files not opened" in out
