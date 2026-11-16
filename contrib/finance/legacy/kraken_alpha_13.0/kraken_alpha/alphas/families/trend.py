"""
Reconstructed Trend Family Example
==================================
Multi-timeframe trend alignment (reconstructed, not original Alpha formula).
"""

from __future__ import annotations
from typing import Any, Optional
import pandas as pd
import numpy as np

from ..base import AlphaBase, AlphaSignal


class AlphaTrendMTF(AlphaBase):
    alpha_id = "alpha_trend_mtf_recon"
    family = "trend"
    is_experimental = True
    reconstructed = True

    def compute(
        self,
        ohlc: dict[str, pd.DataFrame],
        features: dict[str, Any],
        orderbook: Optional[dict] = None,
        pair: str = "",
    ) -> Optional[AlphaSignal]:
        # Simple reconstructed multi-TF trend score
        scores = []
        for tf in ["5m", "15m"]:
            df = ohlc.get(tf)
            if df is None or len(df) < 30:
                continue
            close = df["close"].astype(float)
            ema_fast = close.ewm(span=8).mean()
            ema_slow = close.ewm(span=21).mean()
            slope = (ema_fast.iloc[-1] - ema_fast.iloc[-5]) / (ema_fast.iloc[-5] + 1e-12)
            align = 1.0 if ema_fast.iloc[-1] > ema_slow.iloc[-1] else -1.0
            scores.append(align * np.tanh(slope * 50))

        if not scores:
            return None

        direction = float(np.mean(scores))
        confidence = float(min(0.95, abs(direction) * 1.2 + 0.3))

        return AlphaSignal(
            alpha_id=self.alpha_id,
            pair=pair,
            direction=max(-1.0, min(1.0, direction)),
            confidence=confidence,
            horizon="15m",
            edge_estimate_bps=abs(direction) * 12.0,
            family=self.family,
            reconstructed=True,
            is_experimental=True,
            metadata={"scores": scores},
        )
