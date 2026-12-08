"""Tests for krakenbot/evolve/pairs_coint.py (jobs #4773/#5239/#5880, paper only)."""

import json
import math
import random

import pytest

from krakenbot.evolve.pairs_coint import (
    EG_CRIT_5PCT,
    adf_tstat,
    half_life,
    load_log_panel,
    main,
    ols,
    study,
    trade_spread,
)


def ou(n, phi=0.9, sigma=0.01, seed=1):
    rng, s, out = random.Random(seed), 0.0, []
    for _ in range(n):
        s = phi * s + rng.gauss(0, sigma)
        out.append(s)
    return out


def walk(n, sigma=0.01, seed=2):
    rng, s, out = random.Random(seed), 0.0, []
    for _ in range(n):
        s += rng.gauss(0, sigma)
        out.append(s)
    return out


def test_ols_recovers_line_and_validates():
    x = [0.0, 1.0, 2.0, 3.0, 4.0]
    a, b = ols(x, [1 + 2 * v for v in x])
    assert a == pytest.approx(1.0) and b == pytest.approx(2.0)
    with pytest.raises(ValueError):
        ols([1.0, 1.0, 1.0], [1.0, 2.0, 3.0])
    with pytest.raises(ValueError):
        ols([1.0], [1.0])


def test_adf_separates_stationary_from_random_walk():
    assert adf_tstat(ou(600)) < EG_CRIT_5PCT
    assert adf_tstat(walk(600)) > EG_CRIT_5PCT
    with pytest.raises(ValueError):
        adf_tstat([1.0] * 5)
    with pytest.raises(ValueError):
        adf_tstat([1.0] * 20)


def test_half_life_matches_phi():
    hl = half_life(ou(4000, phi=0.9, sigma=0.01, seed=3))
    assert hl == pytest.approx(-math.log(2) / math.log(0.9), rel=0.25)
    assert half_life([float(i) for i in range(50)]) is None   # trending (phi = 1): no mean reversion


def test_trade_spread_hand_example():
    # z entry at -2.5 (long), exit once |z| <= 0.5
    sp = [0.0, -2.5, -1.0, -0.2, 0.0]
    r = trade_spread(sp, 0.0, 1.0, beta=1.0, entry_z=2.0, exit_z=0.5, stop_z=4.0, fee=0.0)
    assert r == [pytest.approx(2.3)]            # long from -2.5, out at -0.2
    r2 = trade_spread(sp, 0.0, 1.0, 1.0, fee=0.01)
    assert r2[0] == pytest.approx(2.3 - 2 * 0.01 * 2)
    short = trade_spread([0.0, 2.5, 0.3], 0.0, 1.0, 1.0, fee=0.0)
    assert short == [pytest.approx(2.2)]        # short spread profits when it falls


def test_trade_spread_stop_end_and_validation():
    assert trade_spread([0.0, -2.5, -4.5], 0.0, 1.0, 1.0, fee=0.0) == [pytest.approx(-2.0)]   # stopped out
    assert trade_spread([0.0, -2.5, -2.4], 0.0, 1.0, 1.0, fee=0.0) == [pytest.approx(0.1)]    # closed at end
    assert trade_spread([0.0, 0.1, -0.1], 0.0, 1.0, 1.0) == []
    # after a stop-out the spread stays beyond the stop: no re-entry churn until it comes back inside entry_z
    stuck = [0.0, -2.5, -4.5, -4.6, -4.7, -4.8, -1.0, -2.2, -0.2]
    r = trade_spread(stuck, 0.0, 1.0, 1.0, fee=0.0)
    assert r == [pytest.approx(-2.0), pytest.approx(2.0)]   # stopped once, re-armed at -1.0, second trade wins
    # entry is refused when the spread is already past the stop level
    assert trade_spread([0.0, -4.5, -0.1], 0.0, 1.0, 1.0, fee=0.0) == []
    with pytest.raises(ValueError):
        trade_spread([0.0], 0.0, 0.0, 1.0)
    with pytest.raises(ValueError):
        trade_spread([0.0], 0.0, 1.0, 1.0, entry_z=1.0, exit_z=2.0)


def synthetic_panel(n=800):
    x = walk(n, 0.01, 11)
    y = [2.0 * a + e for a, e in zip(x, ou(n, 0.9, 0.01, 12))]        # cointegrated with x
    z = walk(n, 0.01, 13)                                              # independent walk
    return {"X": x, "Y": y, "Z": z}


def test_study_flags_the_cointegrated_pair_and_trades_it():
    r = study(synthetic_panel())
    assert r["pairs_tested"] == 3
    assert r["cointegrated_in_sample"] >= 1
    assert r["still_cointegrated_out_of_sample"] >= 1
    assert r["trades"] > 0 and r["mean_net_per_trade"] is not None
    with pytest.raises(ValueError):
        study({"A": [0.0] * 30, "B": [0.0] * 30})


def write(path, logs, start=1000):
    rows = ["ts,open,high,low,close,vwap,volume,count"] + [
        f"{start + 900 * i},{math.exp(v)},{math.exp(v)},{math.exp(v)},{math.exp(v)},1,1,1" for i, v in enumerate(logs)]
    path.write_text("\n".join(rows))


def test_load_panel_and_cli(tmp_path, capsys):
    for k, v in synthetic_panel().items():
        write(tmp_path / f"{k}.csv", v)
    files = [str(f) for f in sorted(tmp_path.glob("*.csv"))]
    grid, panel = load_log_panel(files)
    assert len(grid) == 800 and set(panel) == {"X", "Y", "Z"}
    assert main(files) == 0
    out = json.loads(capsys.readouterr().out)
    assert out["series"] == 3 and out["pairs_tested"] == 3
