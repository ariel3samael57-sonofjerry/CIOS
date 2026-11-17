import io, os, sys
from conftest import BIN, load_script


def test_load_guard_thresholds(monkeypatch):
    g = load_script("cios_load_guard_t", BIN / "cios-load-guard")
    monkeypatch.setattr(g, "cpu_credit_balance", lambda: None)
    monkeypatch.setattr(g, "evolve_running", lambda: False)
    monkeypatch.setattr(g, "langsync_running", lambda: False)
    monkeypatch.setattr(g, "load1", lambda: 0.1)
    monkeypatch.setattr(g, "mem_available_mb", lambda: 600.0)
    monkeypatch.setattr(g, "swap_used_mb", lambda: 10.0)
    monkeypatch.setattr(g, "disk_used_pct", lambda *a: 20.0)
    ok, msg = g.evaluate()
    assert ok and msg.startswith("ok")
    monkeypatch.setattr(g, "load1", lambda: 3.0)
    ok, msg = g.evaluate()
    assert not ok and msg.startswith("skip")


def test_self_improve_log_parsing(tmp_path):
    si = load_script("cios_self_improve_t", BIN / "cios-self-improve")
    log = tmp_path / "cycle.log"
    log.write_text(
        "2026-11-17 01:00:00 EST start\n"
        "Traceback (most recent call last):\n"
        '  File "/home/ec2-user/cios/queue/scheduler.py", line 126, in pick\n'
        "TypeError: composite_score() got an unexpected keyword argument 'id'\n"
        "2026-11-17 01:30:00 EST #56 -> failed: error: RuntimeError: x\n"
        "cios-model: all backends failed: groq: 429 backoff 44s; openrouter: AttributeError\n"
        "cios-model: all backends failed: groq: 429 backoff 7s; openrouter: AttributeError\n")
    sigs = si.parse_errors([log], since=0)
    top = si.rank(sigs)
    assert top[0]["count"] == 2 and "openrouter: AttributeError" in top[0]["sig"]
    tb = [s for s in top if s["kind"] == "traceback"][0]
    assert tb["script"].endswith("scheduler.py") and "TypeError" in tb["sig"]


def test_planner_no_duplicate_lines(tmp_path, monkeypatch):
    os.environ["CIOS_PLANNER_LOG"] = str(tmp_path / "planner.log")
    try:
        p = load_script("queue_planner_t", BIN / "queue-planner")
    finally:
        os.environ.pop("CIOS_PLANNER_LOG", None)
    f = open(p.LOG, "a")
    monkeypatch.setattr(sys, "stdout", f)
    p.log("hello")
    f.flush()
    assert p.LOG.read_text().count("hello") == 1
