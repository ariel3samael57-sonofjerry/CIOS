"""Job #2012: raised trend weight, cut momentum, ATR% floor for vol regime."""

import pathlib
import sys

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from krakenbot import signal_weights as w


def test_weight_deltas():
    d = w.DEFAULT.weights
    assert d["w_trend"] == pytest.approx(0.43)
    assert d["w_momentum"] == pytest.approx(0.0)
    for k in ("w_breakout", "w_volume", "w_meanrev", "w_volregime"):
        assert d[k] == w.PREVIOUS_WEIGHTS[k]
    assert w.DEFAULT.vr_min_atr_pct == 0.003


def test_momentum_no_longer_scores():
    s, why, _ = w.score({"momentum": True}, 0.01)
    assert s == 0.0 and why == []


def test_vol_regime_needs_atr_floor():
    on = {"volatility_regime": True}
    assert w.score(on, 0.0029)[0] == 0.0
    assert w.score(on, None)[0] == 0.0
    assert w.score(on, float("nan"))[0] == 0.0
    assert w.score(on, 0.003)[0] == pytest.approx(0.06)


def test_trend_plus_breakout_passes_min_conf():
    s, why, ok = w.score({"multi_timeframe_trend": True, "breakout": True}, 0.004)
    assert s == pytest.approx(0.61) and not ok
    s, why, ok = w.score({"multi_timeframe_trend": True, "breakout": True,
                          "volatility_regime": True}, 0.004)
    assert ok and why == ["multi_timeframe_trend", "breakout", "volatility_regime"]


def test_with_weight_validates():
    sw = w.DEFAULT.with_weight("w_momentum", 0.1)
    assert w.score({"momentum": True}, 0.01, sw)[0] == pytest.approx(0.1)
    assert w.DEFAULT.weights["w_momentum"] == 0.0  # original unchanged
    with pytest.raises(KeyError):
        w.DEFAULT.with_weight("w_nope", 0.1)
    with pytest.raises(ValueError):
        w.DEFAULT.with_weight("w_trend", 1.5)
