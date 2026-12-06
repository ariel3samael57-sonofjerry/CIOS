"""
Composite signal weights for the paper krakenbot (CIOS repo copy). PAPER ONLY.

Job #2012 (self-dev, targets the signal filter): component precisions showed
volatility_regime (0.2255) ahead of momentum (0.203), and entries with
atr_pct in [0, 0.003) had a false-positive rate of 0.8384 or higher.
Changes against the previous defaults:

- vr_min = 0.003: the volatility-regime component only counts when
  ATR% >= 0.003 (in the old code `vr_min` was a volume-ratio threshold; this
  one is an ATR% floor, so it gets its own name, VR_MIN_ATR_PCT).
- w_trend += 0.15  (0.28 -> 0.43)
- w_momentum -= 0.10 (0.10 -> 0.00)

Kept in its own module, rather than krakenbot/signal_filter.py, so it does
not conflict with the job #2536 emit gate that lives there. It is pure data
plus a scoring function, has no I/O and never places orders.
"""

import math
from dataclasses import dataclass, field, replace

VR_MIN_ATR_PCT = 0.003

PREVIOUS_WEIGHTS = {
    "w_trend": 0.28, "w_breakout": 0.18, "w_volume": 0.16,
    "w_meanrev": 0.12, "w_momentum": 0.10, "w_volregime": 0.06,
}

COMPONENTS = {
    "w_trend": "multi_timeframe_trend", "w_breakout": "breakout",
    "w_volume": "volume", "w_meanrev": "mean_reversion",
    "w_momentum": "momentum", "w_volregime": "volatility_regime",
}


def _job2012_weights() -> dict:
    w = dict(PREVIOUS_WEIGHTS)
    w["w_trend"] = round(w["w_trend"] + 0.15, 6)
    w["w_momentum"] = round(max(0.0, w["w_momentum"] - 0.10), 6)
    return w


@dataclass(frozen=True)
class SignalWeights:
    weights: dict = field(default_factory=_job2012_weights)
    vr_min_atr_pct: float = VR_MIN_ATR_PCT
    min_conf: float = 0.62

    def with_weight(self, name: str, value: float) -> "SignalWeights":
        if name not in COMPONENTS:
            raise KeyError(name)
        if not 0.0 <= value <= 1.0:
            raise ValueError(f"{name} must be in [0, 1], got {value}")
        w = dict(self.weights)
        w[name] = value
        return replace(self, weights=w)


DEFAULT = SignalWeights()


def score(fired: dict, atr_pct: float | None, sw: SignalWeights = DEFAULT):
    """
    Combine fired components into a confidence score.

    fired maps component names ("multi_timeframe_trend", "momentum", ...)
    to truthy values. volatility_regime only counts when
    atr_pct >= sw.vr_min_atr_pct. Returns (score, reasons, passes) where
    passes means score >= sw.min_conf.
    """
    total = 0.0
    why = []
    for key, comp in COMPONENTS.items():
        if not fired.get(comp):
            continue
        if comp == "volatility_regime" and (
                atr_pct is None or math.isnan(atr_pct) or atr_pct < sw.vr_min_atr_pct):
            continue
        wt = sw.weights.get(key, 0.0)
        if wt <= 0.0:
            continue
        total += wt
        why.append(comp)
    total = round(total, 6)
    return total, why, total >= sw.min_conf
