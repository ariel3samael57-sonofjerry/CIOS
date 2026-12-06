"""Job #2578: walk-forward mean-reversion paper harness."""

import itertools
import math
import pathlib
import random
import sys

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from krakenbot import meanrev_harness as mh


def ou(n=3000, theta=0.15, sigma=0.01, seed=2):
    """Mean-reverting log-price around 100 (Ornstein-Uhlenbeck)."""
    rng = random.Random(seed)
    x, out = 0.0, []
    for _ in range(n):
        x += -theta * x + rng.gauss(0, sigma)
        out.append(100 * math.exp(x))
    return out


def trend(n=3000, drift=-0.0015, sigma=0.004, seed=5):
    rng = random.Random(seed)
    p, out = 100.0, []
    for _ in range(n):
        p *= math.exp(drift + rng.gauss(0, sigma))
        out.append(p)
    return out


@pytest.mark.parametrize("variant", ["zscore", "bband", "rsi"])
def test_profits_on_mean_reverting_series(variant):
    _folds, agg = mh.walk_forward(ou(), variant, train=500, test=250, fee=0.0)
    assert agg.trades > 20
    assert agg.net_return > 0


def test_loses_in_steady_downtrend_with_fees():
    _folds, agg = mh.walk_forward(trend(), "zscore", train=500, test=250)
    assert agg.net_return < 0


def test_no_lookahead_future_bars_do_not_change_past_folds():
    c = ou()
    folds_a, _ = mh.walk_forward(c, "bband", train=500, test=250)
    c2 = c[:1500] + [x * 3 for x in c[1500:]]  # rewrite the future
    folds_b, _ = mh.walk_forward(c2, "bband", train=500, test=250)
    for fa, fb in zip(folds_a, folds_b, strict=True):
        if fa.test[1] <= 1500:
            assert fa == fb


def test_fees_reduce_return():
    p = mh.Params("zscore", 20, 1.5)
    c = ou()
    assert mh.run_variant(c, p, fee=0.01).net_return < mh.run_variant(c, p, fee=0.0).net_return


def test_position_closed_by_end_of_window():
    c = [100.0] * 30 + [90.0] + [91.0] * 30
    p = mh.Params("zscore", 20, 1.5, max_hold=1000)
    st = mh.run_variant(c, p, 0, 40, fee=0.0)
    assert st.trades == 1  # entered at the 90 dip and force-closed at bar 39


def test_bband_waits_for_confirmation():
    c = [100.0] * 30 + [90.0, 89.0, 99.5] + [100.5] * 10
    z = mh.Params("zscore", 20, 1.5, max_hold=1000)
    b = mh.Params("bband", 20, 1.5, max_hold=1000)
    sz = mh.run_variant(c, z, fee=0.0)
    sb = mh.run_variant(c, b, fee=0.0)
    assert sz.trades >= 1 and sb.trades >= 1
    assert sb.net_return != sz.net_return  # different entry bar


def test_folds_are_contiguous_and_cover_tail():
    c = ou(n=2000)
    folds, _ = mh.walk_forward(c, "rsi", train=400, test=300)
    assert folds[0].train == (0, 400)
    for a, b in itertools.pairwise(folds):
        assert a.test[1] == b.test[0]
    assert folds[-1].test[1] <= 2000
    assert 2000 - folds[-1].test[1] < 300


def test_summary_keys():
    s = mh.summary(ou(n=1500), 500, 250)
    assert set(s) == {"zscore", "bband", "rsi"}
    assert all(0 <= v["win_rate"] <= 1 for v in s.values())


def test_validation():
    with pytest.raises(ValueError):
        mh.Params("momentum")
    with pytest.raises(ValueError):
        mh.walk_forward(ou(n=100), "zscore", train=500, test=250)
    with pytest.raises(ValueError):
        mh.walk_forward(ou(), "zscore", 500, 250, grid=[mh.Params("rsi")])
    with pytest.raises(ValueError):
        mh.run_variant([100, 0, 100], mh.Params("rsi"))
