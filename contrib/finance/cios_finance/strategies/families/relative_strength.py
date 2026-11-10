"""Reconstructed Relative Strength Family Example"""

from __future__ import annotations
from typing import Any, Optional
import pandas as pd
import numpy as np
from ..base import AlphaBase, AlphaSignal


class AlphaRelativeStrength(AlphaBase):
    alpha_id = "alpha_rs_recon"
    family = "relative_strength"
    is_experimental = True
    reconstructed = True

    def compute(self, ohlc, features, orderbook=None, pair=""):
        # Placeholder: in full system this would compare vs basket / BTC
        df = ohlc.get("15m")
        if df is None or len(df) < 30:
            return None
        close = df["close"].astype(float)
        ret_15 = close.pct_change(10).iloc[-1]
        direction = float(np.tanh(ret_15 * 40))
        conf = float(min(0.8, abs(direction) + 0.3))
        return AlphaSignal(
            alpha_id=self.alpha_id, pair=pair, direction=direction,
            confidence=conf, horizon="15m", edge_estimate_bps=abs(direction)*11,
            family=self.family, reconstructed=True, is_experimental=True,
        )
