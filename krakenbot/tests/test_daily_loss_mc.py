"""Tests for krakenbot/evolve/daily_loss_mc.py (job #5750, paper only)."""

import json

import pytest

from krakenbot.evolve.daily_loss_mc import load_returns, main, simulate, sweep


def test_all_wins_compound_exactly():
    r = simulate([0.01], 1.0, None, trades_per_day=2, days=3, n_paths=5)
    assert r["median_final"] == pytest.approx(1.01 ** 6)
    assert r["ruin_frac"] == 0.0 and r["mean_max_drawdown"] == 0.0 and r["halted_day_frac"] == 0.0


def test_daily_limit_stops_the_day_after_a_big_loss():
    # every trade loses 10%; limit 5% -> exactly one trade per day, so 5 days = 0.9**5
    capped = simulate([-0.10], 1.0, 0.05, trades_per_day=4, days=5, n_paths=3)
    free = simulate([-0.10], 1.0, None, trades_per_day=4, days=5, n_paths=3)
    assert capped["median_final"] == pytest.approx(0.9 ** 5)
    assert free["median_final"] == pytest.approx(0.9 ** 20)
    assert capped["halted_day_frac"] == pytest.approx(1.0)       # 3 skipped trades each day (day counts once)
    assert capped["median_final"] > free["median_final"]


def test_limit_above_loss_does_not_bind():
    r = simulate([-0.01], 1.0, 0.5, trades_per_day=3, days=2, n_paths=2)
    assert r["median_final"] == pytest.approx(0.99 ** 6) and r["halted_day_frac"] == 0.0


def test_deterministic_and_validation():
    pool = [0.02, -0.03, 0.01, -0.01]
    assert simulate(pool, 1, 0.05, n_paths=50, seed=3) == simulate(pool, 1, 0.05, n_paths=50, seed=3)
    for bad in ({"returns": [], "f": 1, "limit": None}, {"returns": pool, "f": 3, "limit": None},
                {"returns": pool, "f": 1, "limit": 1.5}, {"returns": pool, "f": 1, "limit": 0.05, "days": 0}):
        with pytest.raises(ValueError):
            simulate(bad.pop("returns"), bad.pop("f"), bad.pop("limit"), **bad)


def test_ruin_flagged_when_oversized():
    r = simulate([-0.6], 1.0, None, trades_per_day=1, days=2, n_paths=4)
    assert r["ruin_frac"] == 1.0
    z = simulate([-2.0], 2.0, None, trades_per_day=1, days=3, n_paths=2)    # equity floored at 0, never negative
    assert z["median_final"] == 0.0


def test_load_returns_pairs_signal_with_exit(tmp_path):
    ev = [
        {"event": "EXIT_SIGNAL", "pair": "AAAUSD", "entry": 10.0, "qty": 5.0, "ts": 1000},
        {"event": "PAPER_EXIT", "pair": "AAAUSD", "pnl": 2.5, "ts": 1010},
        {"event": "PAPER_EXIT", "pair": "ORPHAN", "pnl": 9.0, "ts": 1020},          # no signal: skipped
        {"event": "EXIT_SIGNAL", "pair": "BBBUSD", "entry": 4.0, "qty": 0, "ts": 1030},  # zero notional
        {"event": "EXIT_SIGNAL", "pair": "CCCUSD", "entry": 2.0, "qty": 10.0, "ts": 1040},
        {"event": "PAPER_EXIT", "pair": "CCCUSD", "pnl": -1.0, "ts": 1040 + 86400},
    ]
    p = tmp_path / "j.jsonl"
    p.write_text("\n".join(json.dumps(e) for e in ev) + "\nnot json PAPER_EXIT\n")
    rets, days = load_returns(str(p))
    assert rets == [pytest.approx(0.05), pytest.approx(-0.05)]
    assert days == pytest.approx((1040 + 86400 - 1010) / 86400)


def test_sweep_and_cli(tmp_path, capsys):
    rows = sweep([0.01, -0.02], [0.5, 1.0], [None, 0.05], n_paths=10, days=2)
    assert len(rows) == 4 and {r["limit"] for r in rows} == {None, 0.05}
    p = tmp_path / "j.jsonl"
    ev = []
    for i in range(6):
        ev.append({"event": "EXIT_SIGNAL", "pair": "P", "entry": 1.0, "qty": 100.0, "ts": i * 43200})
        ev.append({"event": "PAPER_EXIT", "pair": "P", "pnl": (1 if i % 2 else -1) * 2.0, "ts": i * 43200 + 5})
    p.write_text("\n".join(json.dumps(e) for e in ev))
    assert main([str(p), "--paths", "20", "--fractions", "1", "--limits", "none,0.05"]) == 0
    out = json.loads(capsys.readouterr().out)
    assert out["trades"] == 6 and len(out["rows"]) == 2
    empty = tmp_path / "e.jsonl"
    empty.write_text("")
    assert main([str(empty)]) == 1
