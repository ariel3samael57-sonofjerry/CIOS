"""Tests for krakenbot/session_risk_cap.py (job #4649, paper only)."""

import json

import pytest

from krakenbot.session_risk_cap import (
    DAY_SECONDS,
    Trade,
    load_journal,
    main,
    session_of,
    simulate,
)

H = 3600
D0 = 20_000 * DAY_SECONDS  # a UTC midnight


def test_session_boundaries():
    assert session_of(D0) == "asian"
    assert session_of(D0 + 8 * H - 1) == "asian"
    assert session_of(D0 + 8 * H) == "london"
    assert session_of(D0 + 13 * H) == "ny"  # overlap counts as NY
    assert session_of(D0 + 21 * H) == "off"
    assert session_of(D0 + 24 * H) == "asian"
    with pytest.raises(ValueError):
        session_of(float("nan"))


def test_cap_blocks_rest_of_session_day():
    trades = [Trade(D0 + 1 * H, -3.0), Trade(D0 + 2 * H, -3.0),
              Trade(D0 + 3 * H, 10.0), Trade(D0 + 9 * H, 4.0)]
    r = simulate(trades, cap=5.0)
    # After -6 in Asia the +10 Asia trade is skipped; London is unaffected.
    assert r["capped"]["trades"] == 3
    assert r["capped"]["total_pnl"] == pytest.approx(-2.0)
    assert r["skipped"] == 1 and r["skipped_pnl"] == pytest.approx(10.0)
    assert r["baseline"]["total_pnl"] == pytest.approx(8.0)
    assert r["per_session"]["asian"] == {"kept": 2, "skipped": 1,
                                         "kept_pnl": -6.0, "skipped_pnl": 10.0}
    assert r["per_session"]["london"]["kept"] == 1


def test_cap_resets_next_day():
    trades = [Trade(D0 + H, -6.0), Trade(D0 + 2 * H, -1.0),
              Trade(D0 + DAY_SECONDS + H, -1.0)]
    r = simulate(trades, cap=5.0)
    assert r["skipped"] == 1
    assert r["capped"]["trades"] == 2


def test_unsorted_input_and_drawdown():
    trades = [Trade(D0 + 3 * H, 1.0), Trade(D0 + H, 2.0), Trade(D0 + 2 * H, -4.0)]
    r = simulate(trades, cap=100.0)
    # Time order: +2, -4, +1 -> peak 2, trough -2 -> drawdown 4.
    assert r["baseline"]["max_drawdown"] == pytest.approx(4.0)
    assert r["capped"] == r["baseline"]


def test_max_trades():
    trades = [Trade(D0 + 14 * H + i, 1.0) for i in range(5)]
    r = simulate(trades, cap=1.0, max_trades=2)
    assert r["capped"]["trades"] == 2 and r["skipped"] == 3


def test_validation():
    with pytest.raises(ValueError):
        simulate([], cap=0)
    with pytest.raises(ValueError):
        simulate([], cap=1, max_trades=0)
    with pytest.raises(ValueError):
        simulate([Trade(D0, float("inf"))], cap=1)
    r = simulate([], cap=1)
    assert r["baseline"]["trades"] == 0 and r["per_session"] == {}


def test_load_journal_and_cli(tmp_path, capsys):
    p = tmp_path / "journal.jsonl"
    lines = [
        {"ts": D0 + H, "event": "PAPER_EXIT", "pair": "ALGOUSD", "pnl": -2.5},
        {"ts": D0 + H, "event": "PAPER_FILL", "pair": "ALGOUSD", "qty": 1},
        {"ts": D0 + 2 * H, "event": "PAPER_EXIT", "pair": "INJUSD", "pnl": 1.5},
    ]
    p.write_text("\n".join(json.dumps(x) for x in lines) + "\nnot json PAPER_EXIT\n")
    trades = load_journal(str(p))
    assert [t.pair for t in trades] == ["ALGOUSD", "INJUSD"]
    assert main([str(p), "--caps", "1,5"]) == 0
    out = json.loads(capsys.readouterr().out)
    assert out["trades_loaded"] == 2
    assert out["runs"][0]["skipped"] == 1 and out["runs"][1]["skipped"] == 0
