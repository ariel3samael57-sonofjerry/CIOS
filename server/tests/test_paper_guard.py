"""Tests for cios_paper_guard: journal START scan and paper-mode decision."""
import json
from pathlib import Path

from conftest import BIN, load_script

pg = load_script("cios_paper_guard", BIN / "cios_paper_guard.py")

PAPER_CMD = ".venv/bin/python -m krakenbot.cli start-paper"
LIVE_CMD = ".venv/bin/python -m krakenbot.cli start-live"
PAPER_START = {"ts": 1_000_000.0, "event": "START", "live": False,
               "execute_orders": False, "mode": "paper"}
LIVE_START = {"ts": 1_000_000.0, "event": "START", "live": True,
              "execute_orders": True, "mode": "live"}


def _write_journal(path: Path, events, prefix_bytes=0):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("wb") as f:
        if prefix_bytes:
            # Pad with non-START events so a 256 KiB tail would miss the START.
            pad_line = json.dumps({"event": "TICK", "i": 0}) + "\n"
            raw = pad_line.encode()
            n = max(1, prefix_bytes // len(raw))
            f.write(raw * n)
        for ev in events:
            f.write((json.dumps(ev) + "\n").encode())


def test_finds_start_past_short_tail(tmp_path):
    journal = tmp_path / "journal.jsonl"
    _write_journal(journal, [PAPER_START], prefix_bytes=0)
    # Now put START first, then >256 KiB of later events (the real bug).
    start_then_many = tmp_path / "data" / "journal.jsonl"
    start_then_many.parent.mkdir(parents=True, exist_ok=True)
    with start_then_many.open("wb") as f:
        f.write((json.dumps(PAPER_START) + "\n").encode())
        pad = (json.dumps({"event": "TICK", "n": 1}) + "\n").encode()
        # 300 KiB of ticks after START, like a long-running paper process.
        f.write(pad * ((300 * 1024 // len(pad)) + 1))
    ev = pg.find_last_start(start_then_many)
    assert ev is not None
    assert ev["mode"] == "paper" and ev["live"] is False
    # The old 256 KiB tail would not have seen this START.
    size = start_then_many.stat().st_size
    assert size > 262144


def test_last_start_is_the_most_recent(tmp_path):
    journal = tmp_path / "journal.jsonl"
    first = dict(PAPER_START, ts=1.0)
    later_live = dict(LIVE_START, ts=2.0)
    _write_journal(journal, [first, {"event": "TICK"}, later_live, {"event": "TICK"}])
    ev = pg.find_last_start(journal)
    assert ev["live"] is True and ev["ts"] == 2.0


def test_finds_start_in_rotated_sibling(tmp_path):
    data = tmp_path / "data"
    live = data / "journal.jsonl"
    rotated = data / "journal-1.jsonl"
    _write_journal(live, [{"event": "TICK"}])
    _write_journal(rotated, [PAPER_START, {"event": "TICK"}])
    ev = pg.find_last_start(live)
    assert ev is not None and ev["mode"] == "paper"


def test_paper_start_passes_guard():
    ok, inc, used = pg.evaluate_paper_guard(
        PAPER_START, paper_alive=True, cmd=PAPER_CMD, live_procs=[], process_start=1_000_000.0)
    assert ok and inc is None and used["mode"] == "paper"


def test_live_start_inactive_even_if_cmdline_is_paper():
    """Live mode in the START event must still fail the guard (strict)."""
    ok, inc, used = pg.evaluate_paper_guard(
        LIVE_START, paper_alive=True, cmd=PAPER_CMD, live_procs=[], process_start=1_000_000.0)
    assert not ok
    assert inc is not None and inc[0] == "paper_guard_inactive"
    assert "live=True" in inc[1] and "execute_orders=True" in inc[1]
    assert used is LIVE_START or used["live"] is True


def test_execute_orders_true_is_inactive():
    start = {"ts": 1_000_000.0, "event": "START", "live": False,
             "execute_orders": True, "mode": "paper"}
    ok, inc, _ = pg.evaluate_paper_guard(
        start, paper_alive=True, cmd=PAPER_CMD, live_procs=[], process_start=1_000_000.0)
    assert not ok and inc[0] == "paper_guard_inactive"


def test_no_start_falls_back_to_start_paper_cmdline():
    ok, inc, used = pg.evaluate_paper_guard(
        None, paper_alive=True, cmd=PAPER_CMD, live_procs=[], process_start=1_000_000.0)
    assert ok and inc is None and used is None


def test_no_start_unknown_if_cmdline_not_paper():
    ok, inc, _ = pg.evaluate_paper_guard(
        None, paper_alive=True, cmd="python -m krakenbot.cli", live_procs=[], process_start=None)
    assert not ok
    assert inc[0] == "paper_guard_unknown"
    assert "no START line" in inc[1]


def test_stale_live_start_ignored_when_current_cmd_is_paper():
    stale = dict(LIVE_START, ts=100.0)  # well before process start
    ok, inc, used = pg.evaluate_paper_guard(
        stale, paper_alive=True, cmd=PAPER_CMD, live_procs=[], process_start=1_000_000.0)
    assert ok and inc is None and used is None


def test_live_cmdline_never_passes_even_with_paper_start():
    ok, inc, used = pg.evaluate_paper_guard(
        PAPER_START, paper_alive=False, cmd=LIVE_CMD,
        live_procs=[(1, LIVE_CMD)], process_start=1_000_000.0)
    assert not ok and inc is None
    assert used is not None and used["mode"] == "paper"


def test_mode_none_with_paper_flags_still_passes():
    start = {"ts": 1_000_000.0, "event": "START", "live": False, "execute_orders": False}
    ok, inc, _ = pg.evaluate_paper_guard(
        start, paper_alive=True, cmd=PAPER_CMD, live_procs=[], process_start=1_000_000.0)
    assert ok and inc is None


def test_empty_journal(tmp_path):
    journal = tmp_path / "journal.jsonl"
    journal.write_bytes(b"")
    assert pg.find_last_start(journal) is None
    assert pg.find_last_start(tmp_path / "missing.jsonl") is None
