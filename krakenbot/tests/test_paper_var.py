"""Job #2568: paper VaR metrics."""

import json
import math
import pathlib
import random
import statistics
import sys

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from krakenbot import paper_var as pv


def test_historical_var_matches_linear_quantile():
    rets = [i / 100 for i in range(-10, 10)]  # -0.10 .. 0.09, 20 values
    # 5% linear quantile: pos = 0.05 * 19 = 0.95 -> -0.10 + 0.95 * 0.01
    assert pv.historical_var(rets, 0.95) == pytest.approx(0.0905)
    assert pv.historical_es(rets, 0.95) == pytest.approx(0.10)


def test_var_is_zero_when_tail_is_a_gain():
    assert pv.historical_var([0.01, 0.02, 0.03], 0.95) == 0.0
    assert pv.historical_es([0.01, 0.02, 0.03], 0.95) == 0.0


def test_parametric_matches_closed_form():
    rng = random.Random(7)
    rets = [rng.gauss(0.001, 0.02) for _ in range(5000)]
    mu, sd = statistics.fmean(rets), statistics.stdev(rets)
    z = statistics.NormalDist().inv_cdf(0.01)
    assert pv.parametric_var(rets, 0.99) == pytest.approx(-(mu + z * sd))
    es = pv.parametric_es(rets, 0.99)
    assert es > pv.parametric_var(rets, 0.99)
    # On Gaussian data the historical estimate is close to the model one.
    assert pv.historical_var(rets, 0.99) == pytest.approx(pv.parametric_var(rets, 0.99), rel=0.1)


def test_cornish_fisher_symmetric_thin_tails():
    rets = [-0.02, -0.01, 0.0, 0.01, 0.02] * 40  # zero skew, excess kurtosis -1.3
    mu, sd = statistics.fmean(rets), statistics.stdev(rets)
    for c in (0.95, 0.99):
        z = statistics.NormalDist().inv_cdf(1 - c)
        zcf = z + (z**3 - 3 * z) * (-1.3) / 24
        assert pv.cornish_fisher_var(rets, c) == pytest.approx(-(mu + zcf * sd))
    # Thin tails shrink the far-tail (99%) VaR below the Gaussian one.
    assert pv.cornish_fisher_var(rets, 0.99) < pv.parametric_var(rets, 0.99)


def test_cornish_fisher_penalises_fat_left_tail():
    rng = random.Random(11)
    rets = [rng.gauss(0.0, 0.01) for _ in range(3000)] + [-0.08] * 30
    assert pv.cornish_fisher_var(rets, 0.99) > pv.parametric_var(rets, 0.99)


def test_es_at_least_var():
    rng = random.Random(3)
    rets = [rng.gauss(0, 0.03) for _ in range(1000)]
    for c in (0.9, 0.95, 0.99):
        assert pv.historical_es(rets, c) >= pv.historical_var(rets, c)


def test_scale_var_sqrt_time():
    assert pv.scale_var(0.02, 4) == pytest.approx(0.04)
    with pytest.raises(ValueError):
        pv.scale_var(-0.1, 1)


def test_kupiec_known_values():
    lr, p = pv.kupiec_pof(5, 100, 0.95)  # exactly expected rate
    assert lr == pytest.approx(0.0, abs=1e-12)
    assert p == pytest.approx(1.0)
    lr, p = pv.kupiec_pof(15, 100, 0.95)  # far too many breaches
    assert lr > 3.84
    assert p < 0.05
    lr0, p0 = pv.kupiec_pof(0, 250, 0.99)
    assert lr0 == pytest.approx(-2 * 250 * math.log(0.99))
    assert 0 < p0 < 1


def test_returns_from_equity_and_validation():
    assert pv.returns_from_equity([100, 110, 99]) == pytest.approx([0.1, -0.1])
    with pytest.raises(ValueError):
        pv.returns_from_equity([100, 0])
    with pytest.raises(ValueError):
        pv.historical_var([], 0.95)
    with pytest.raises(ValueError):
        pv.historical_var([0.1, float("nan")], 0.95)
    with pytest.raises(ValueError):
        pv.historical_var([0.1], 1.0)


def test_returns_from_journal(tmp_path):
    p = tmp_path / "journal.jsonl"
    lines = [
        {"event": "PAPER_POSITION", "pair": "XBTUSD", "qty": 1},
        {"event": "PAPER_EXIT", "pnl": 25.0, "fee": 5.0},
        {"event": "PAPER_EXIT", "pnl": -40.0, "fee": 0},
        {"event": "PAPER_EXIT", "pnl": "bad"},
    ]
    p.write_text("\n".join(json.dumps(x) for x in lines) + "\nnot json\n")
    assert pv.returns_from_journal(str(p), 1000.0) == pytest.approx([0.02, -0.04])


def test_var_report_fields():
    rng = random.Random(5)
    rets = [rng.gauss(0, 0.01) for _ in range(500)]
    rep = pv.var_report(rets, 0.95, horizon=4)
    d = rep.as_dict()
    assert d["n"] == 500
    assert d["horizon_var"] == pytest.approx(2 * d["historical_var"])
    assert 0 <= d["kupiec_p"] <= 1
    assert d["exceptions"] <= 0.05 * 500 + 1
