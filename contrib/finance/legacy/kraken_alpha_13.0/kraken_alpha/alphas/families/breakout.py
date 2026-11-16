"""Reconstructed Breakout Family Example"""

from __future__ import annotations
from typing import Any, Optional
import pandas as pd
import numpy as np
from ..base import AlphaBase, AlphaSignal


class AlphaBreakout(AlphaBase):
    alpha_id = "alpha_breakout_recon"
    family = "breakout"
    is_experimental = True
    reconstructed = True

    def compute(self, ohlc, features, orderbook=None, pair=""):
        df = ohlc.get("15m")
        if df is None or len(df) < 40:
            return None
        high = df["high"].astype(float)
        close = df["close"].astype(float)
        recent_high = high.iloc[-20:-1].max()
        dist = (close.iloc[-1] - recent_high) / (recent_high + 1e-12)
        direction = float(np.clip(dist * 15, -1, 1))
        conf = float(min(0.85, abs(direction) * 1.5 + 0.2))
        return AlphaSignal(
            alpha_id=self.alpha_id, pair=pair, direction=direction,
            confidence=conf, horizon="15m", edge_estimate_bps=abs(direction)*14,
            family=self.family, reconstructed=True, is_experimental=True,
        )
