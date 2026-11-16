"""Reconstructed Volume Confirmation Family Example"""

from __future__ import annotations
from typing import Any, Optional
import pandas as pd
import numpy as np
from ..base import AlphaBase, AlphaSignal


class AlphaVolumeConfirm(AlphaBase):
    alpha_id = "alpha_volume_recon"
    family = "volume"
    is_experimental = True
    reconstructed = True

    def compute(self, ohlc, features, orderbook=None, pair=""):
        df = ohlc.get("5m")
        if df is None or len(df) < 25:
            return None
        vol = df["volume"].astype(float)
        close = df["close"].astype(float)
        vol_ratio = vol.iloc[-1] / (vol.rolling(20).mean().iloc[-1] + 1e-12)
        ret = close.pct_change().iloc[-1]
        direction = float(np.sign(ret) * np.clip((vol_ratio - 1.0) * 0.8, 0, 1))
        conf = float(min(0.75, abs(direction) + 0.25))
        return AlphaSignal(
            alpha_id=self.alpha_id, pair=pair, direction=direction,
            confidence=conf, horizon="5m", edge_estimate_bps=abs(direction)*7,
            family=self.family, reconstructed=True, is_experimental=True,
        )
