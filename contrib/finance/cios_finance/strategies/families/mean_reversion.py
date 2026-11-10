"""Reconstructed Mean-Reversion Family Example"""

from __future__ import annotations
from typing import Any, Optional
import pandas as pd
import numpy as np
from ..base import AlphaBase, AlphaSignal


class AlphaMeanReversion(AlphaBase):
    alpha_id = "alpha_mr_recon"
    family = "mean_reversion"
    is_experimental = True
    reconstructed = True

    def compute(self, ohlc, features, orderbook=None, pair=""):
        df = ohlc.get("5m")
        if df is None or len(df) < 30:
            return None
        close = df["close"].astype(float)
        ma = close.rolling(20).mean()
        z = (close.iloc[-1] - ma.iloc[-1]) / (close.rolling(20).std().iloc[-1] + 1e-12)
        direction = float(-np.tanh(z * 0.8))  # fade extremes
        conf = float(min(0.8, abs(z) * 0.3 + 0.2))
        return AlphaSignal(
            alpha_id=self.alpha_id, pair=pair, direction=direction,
            confidence=conf, horizon="5m", edge_estimate_bps=abs(direction)*9,
            family=self.family, reconstructed=True, is_experimental=True,
        )
