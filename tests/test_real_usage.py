"""Usage files and logs as they come: wrong sums that looked right and a crash."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import test_quick_spend as base  # noqa: E402

call, csvfile, logs, run, Q = base.call, base.csvfile, base.logs, base.run, base.Q


def test_input_that_holds_the_cached_tokens_is_not_counted_twice():
    for cached in ("input_cached_tokens", "cached_input_tokens"):
        code, _, err = run("--csv", csvfile("model,input_tokens,%s,output_tokens\nclaude-opus-5-6,1000000,900000,0\n" % cached))
        assert code == 2 and "input_tokens" in err, (cached, err)
    for fresh in ("input_uncached_tokens", "uncached_input_tokens"):
        code, out, _ = run("--csv", csvfile("model,input_tokens,input_cached_tokens,%s,output_tokens\nclaude-opus-5-6,1000000,900000,100000,0\n" % fresh))
        assert code == 0 and "WORTH ABOUT $0.58" in out, out   # 0.1M at 4 and 0.9M at 0.20


def test_total_of_the_cache_writes_next_to_its_parts():
    rows = "model,input_tokens,cache_creation_input_tokens,cache_write_5m,cache_write_1h,output_tokens\nclaude-opus-5-6,0,2000000,1000000,1000000,0\n"
    assert "WORTH ABOUT $13.00" in run("--csv", csvfile(rows))[1]   # 5 + 8
    code, out, _ = run("--csv", csvfile("model,input_tokens,cache_creation_input_tokens,ephemeral_1h_input_tokens,output_tokens\nclaude-opus-5-6,0,2000000,1000000,0\n"))
    assert "WORTH ABOUT $13.00" in out, out


def test_unknown_cache_column_is_said():
    out = run("--csv", csvfile("model,input_tokens,cached_hits,output_tokens\nclaude-opus-5-6,1,5,0\n"))[1]
    assert "NOT COUNTED" in out and "cached_hits" in out, out


def test_own_price_file_without_sonnet():
    p = pathlib.Path(base.tempfile.mkdtemp()) / "p.json"
    p.write_text('{"models": {"opus-5.6": {"input": 4, "write_5m": 5, "write_1h": 8, "read": 0.2, "output": 20}}}')
    code, out, _ = run("--csv", csvfile("model,input_tokens,output_tokens\nclaude-opus-5-6,1000000,0\n"), "--prices", str(p))
    assert code == 0 and "WORTH ABOUT $4.00" in out, out


def test_dearer_long_prompts_are_said():
    code, out, _ = run("--csv", csvfile("model,input_tokens,output_tokens\nclaude-haiku-5-5,40000000,0\n"))
    assert code == 0 and "WORTH ABOUT $4.00" in out and "over 100,000 tokens" in out, out
    assert "over 100,000 tokens" not in run("--csv", csvfile("model,input_tokens,output_tokens\nclaude-opus-5-6,1,0\n"))[1]


def test_broken_csv_is_one_line():
    code, out, err = run("--csv", csvfile("model,input_tokens,output_tokens\nclaude-opus-5-6,1,\"%s\n" % ("1" * 200_000)))
    assert code == 2 and "cannot read" in err and not out, err


def test_today_ends_the_period():
    d = logs({"a.jsonl": [call("1", 0, new=1_000_000, out=0)] + [dict(call("2", 0, new=1_000_000, out=0), timestamp="2026-09-20T09:00:00Z")]})
    _, out, _ = run("--logs", d, "--today", "2026-09-07")
    assert "WORTH ABOUT $4.00" in out and "1 calls after the period" in out, out
    assert "WORTH ABOUT $8.00" in run("--logs", d, "--days", "0")[1]


def test_notebook_read_again_after_an_edit_is_no_waste():
    def use(i, name, key):
        return [{"type": "tool_use", "id": i, "name": name, "input": {key: "/x/a.ipynb"}}]

    def res(i):
        return {"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": i, "content": "x" * 40_000}]}}
    rows = [call("1", 0, content=use("a", "Read", "file_path")), res("a"), call("2", 1, content=use("b", "NotebookEdit", "notebook_path")), res("b"),
            call("3", 2, content=use("c", "Read", "file_path")), res("c"), call("4", 3), call("5", 4)]
    assert "read twice" not in run("--logs", logs({"a.jsonl": rows}), "--days", "0")[1]
