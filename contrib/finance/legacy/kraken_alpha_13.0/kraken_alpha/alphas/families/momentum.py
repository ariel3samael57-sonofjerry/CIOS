"""Reconstructed Momentum Family Example"""

from __future__ import annotations
from typing import Any, Optional
import pandas as pd
import numpy as np
from ..base import AlphaBase, AlphaSignal


class AlphaMomentum(AlphaBase):
    alpha_id = "alpha_momentum_recon"
    family = "momentum"
    is_experimental = True
    reconstructed = True

    def compute(self, ohlc, features, orderbook=None, pair=""):
        df = ohlc.get("5m")
        if df is None or len(df) < 20:
            return None
        close = df["close"].astype(float)
        ret = close.pct_change(5).iloc[-1]
        direction = float(np.tanh(ret * 80))
        conf = float(min(0.9, abs(direction) + 0.25))
        return AlphaSignal(
            alpha_id=self.alpha_id, pair=pair, direction=direction,
            confidence=conf, horizon="5m", edge_estimate_bps=abs(direction)*10,
            family=self.family, reconstructed=True, is_experimental=True,
        )
