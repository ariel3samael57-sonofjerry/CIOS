"""Tests for krakenbot/evolve/regime_hybrid.py (jobs #4741/#5455, paper only)."""

import json
import math

import pytest

from krakenbot.evolve.regime_hybrid import (
    compare,
    efficiency_ratio,
    load_closes,
    main,
    run,
    zscore,
)


def test_efficiency_ratio_extremes():
    line = [float(i) for i in range(1, 30)]
    chop = [100.0 + (1 if i % 2 else -1) for i in range(30)]
    assert efficiency_ratio(line, 10)[-1] == pytest.approx(1.0)
    assert efficiency_ratio(chop, 10)[-1] == pytest.approx(0.0, abs=0.11)
    assert efficiency_ratio(line, 10)[:10] == [None] * 10
    assert efficiency_ratio([5.0] * 20, 5)[-1] == 0.0
    with pytest.raises(ValueError):
        efficiency_ratio(line, 0)


def test_zscore_hand_value_and_validation():
    z = zscore([1.0, 2.0, 3.0, 4.0, 10.0], 5)
    m = 4.0
    sd = math.sqrt(sum((x - m) ** 2 for x in [1, 2, 3, 4, 10]) / 5)
    assert z[-1] == pytest.approx((10 - m) / sd)
    assert zscore([3.0] * 6, 3)[-1] == 0.0
    with pytest.raises(ValueError):
        zscore([1.0, 2.0], 1)


def test_run_validation():
    with pytest.raises(ValueError):
        run([1.0] * 50, mode="nope")
    with pytest.raises(ValueError):
        run([1.0] * 50, er_lo=0.5, er_hi=0.2)


def trend_then_drop():
    return [100.0] * 25 + [100 + i for i in range(1, 31)] + [130 - 3 * i for i in range(1, 15)]


def test_breakout_enters_on_new_high_exits_on_new_low():
    c = trend_then_drop()
    r = run(c, "breakout", n=10, donch=10, fee=0.0)
    assert len(r) >= 1 and r[0] > 0                      # rides the uptrend, exits on the break lower
    assert run(c, "breakout", n=10, donch=10, fee=0.01)[0] < r[0]


def test_meanrev_buys_a_dip_and_sells_the_snapback():
    c = [100.0 + (0.2 if i % 2 else -0.2) for i in range(40)] + [96.0, 99.0, 100.0, 100.2, 100.1, 100.0]
    r = run(c, "meanrev", n=20, z_in=2.0, z_out=0.0, fee=0.0)
    assert r and r[0] > 0.02            # bought ~96, sold back near the mean


def test_hybrid_is_flat_in_the_middle_band_and_gates_by_regime():
    c = trend_then_drop()
    # er_hi = 1.0 is reached only on a perfectly straight line: a sawtooth uptrend never qualifies as trending
    saw = [100 + i * 0.5 + (2 if i % 2 else 0) for i in range(60)]
    assert run(saw, "hybrid", n=10, donch=10, er_hi=1.0, er_lo=0.0, fee=0.0) == []
    assert run(saw, "breakout", n=10, donch=10, fee=0.0) != []
    gated = run(c, "hybrid", n=10, donch=10, er_hi=0.5, er_lo=0.1, fee=0.0)
    ungated = run(c, "breakout", n=10, donch=10, fee=0.0)
    assert len(gated) <= len(ungated)


def test_load_compare_and_cli(tmp_path, capsys):
    c = (trend_then_drop() * 2)
    rows = ["ts,open,high,low,close,vwap,volume,count"] + [
        f"{i},{x},{x},{x},{x},{x},1,1" for i, x in enumerate(c)] + ["bad,row"]
    p = tmp_path / "a.csv"
    p.write_text("\n".join(rows))
    assert len(load_closes(p)) == len(c)
    out = compare([str(p)], n=10, donch=10)
    assert set(out) == {"breakout", "meanrev", "hybrid"}
    assert out["hybrid"]["trades"] <= out["breakout"]["trades"] + out["meanrev"]["trades"]
    assert main([str(p)]) == 0
    assert "hybrid" in json.loads(capsys.readouterr().out)
