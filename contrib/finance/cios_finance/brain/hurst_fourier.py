"""Hurst + Fourier brain (GlobalQuantSystem V4 ``AIBrainV4``).

V1 gated on Hurst >= 0.55, V2 on >= 0.52, V4 on > 0.65. The threshold is
a parameter here; 0.65 (V4) is the default.
"""

from __future__ import annotations

import pandas as pd

from ..features.indicators import dominant_cycle, hurst_exponent

BULLISH = "BULLISH_TREND"
BEARISH = "BEARISH_TREND"
NEUTRAL = "STAY_NEUTRAL"


class HurstFourierBrain:
    def __init__(self, hurst_threshold: float = 0.65):
        self.hurst_threshold = hurst_threshold

    def analyse(self, df: pd.DataFrame) -> dict:
        close = df["close"].astype(float).to_numpy()
        h = hurst_exponent(close)
        cycle = dominant_cycle(close)
        # The V4 code used the sign of the FFT frequency, which is not a
        # direction. Direction now comes from the recent slope; the cycle is
        # kept as a diagnostic.
        lookback = min(len(close) - 1, 20)
        slope = (close[-1] - close[-1 - lookback]) / close[-1 - lookback] if lookback > 0 else 0.0
        if h > self.hurst_threshold and slope > 0:
            signal = BULLISH
        elif h > self.hurst_threshold and slope < 0:
            signal = BEARISH
        else:
            signal = NEUTRAL
        return {"signal": signal, "hurst": h, "cycle": cycle, "slope": float(slope)}

    def get_signal(self, df: pd.DataFrame) -> str:
        return self.analyse(df)["signal"]
