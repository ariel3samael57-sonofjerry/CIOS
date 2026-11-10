"""Alphas ported from GlobalQuantSystem, NeoCortex and the Drive bots.

All are marked ``reconstructed`` / ``is_experimental`` so the ensemble keeps
them in shadow mode, the same rule Kraken Alpha applies to its own families.
"""

from __future__ import annotations

from typing import Any, Optional

import numpy as np
import pandas as pd

from ..brain.hurst_fourier import BEARISH, BULLISH, HurstFourierBrain
from ..features.indicators import fractal_dimension, rsi, volatility_ratio
from .base import AlphaBase, AlphaSignal


def _pick(ohlc: dict[str, pd.DataFrame], *tfs: str) -> Optional[pd.DataFrame]:
    for tf in tfs:
        df = ohlc.get(tf)
        if df is not None:
            return df
    return None


class AlphaHurstFourier(AlphaBase):
    """GQS V4 ``AIBrainV4`` as an alpha."""

    alpha_id = "alpha_gqs_hurst_fourier"
    family = "trend"
    is_experimental = True

    def compute(self, ohlc, features, orderbook=None, pair=""):
        df = _pick(ohlc, "15m", "5m")
        if df is None or len(df) < 40:
            return None
        res = HurstFourierBrain(self.config.get("hurst_threshold", 0.65)).analyse(df)
        if res["signal"] not in (BULLISH, BEARISH):
            return None
        direction = 1.0 if res["signal"] == BULLISH else -1.0
        conf = float(min(0.95, 0.4 + (res["hurst"] - 0.5)))
        return AlphaSignal(self.alpha_id, pair, direction * min(1.0, abs(res["slope"]) * 20 + 0.3),
                           conf, "15m", 10.0 * conf, self.family, True, True, res)


class AlphaFractalMomentum(AlphaBase):
    """kraken_price_predictor.py ``CryptoPredictor.predict_price_movement``."""

    alpha_id = "alpha_kraken_fractal_momentum"
    family = "momentum"
    is_experimental = True

    def compute(self, ohlc, features, orderbook=None, pair=""):
        df = _pick(ohlc, "5m", "15m")
        if df is None or len(df) < 20:
            return None
        p = df["close"].astype(float).to_numpy()
        momentum = (p[-1] - p[-5]) / p[-5]
        mean_rev = (p[-10:].mean() - p[-1]) / p[-1]
        fd = fractal_dimension(p)
        vr = volatility_ratio(p)
        # The original summed (2 - fd) and (0.01 - vr) into the score, which
        # biased every prediction upward. Those terms now scale confidence.
        score = momentum * 0.6 + mean_rev * 0.4
        if abs(score) < 1e-4:
            return None
        conf = float(np.clip(abs(momentum) * 50 * (2 - fd), 0.0, 0.9))
        return AlphaSignal(self.alpha_id, pair, float(np.tanh(score * 200)), conf, "5m",
                           abs(score) * 1e4 * 0.5, self.family, True, True,
                           {"fractal_dimension": fd, "volatility_ratio": vr})


class AlphaMACross(AlphaBase):
    """forex_com_ai_trade_bot.py ``should_open_position`` (10/30 MA cross + RSI)."""

    alpha_id = "alpha_forex_ma_cross"
    family = "trend"
    is_experimental = True

    def compute(self, ohlc, features, orderbook=None, pair=""):
        df = _pick(ohlc, "15m", "5m")
        if df is None or len(df) < 32:
            return None
        close = df["close"].astype(float)
        fast, slow = close.rolling(10).mean(), close.rolling(30).mean()
        r = rsi(close).iloc[-1]
        crossed_up = fast.iloc[-1] > slow.iloc[-1] and fast.iloc[-2] <= slow.iloc[-2]
        crossed_dn = fast.iloc[-1] < slow.iloc[-1] and fast.iloc[-2] >= slow.iloc[-2]
        if crossed_up and r < 70:
            d = 1.0
        elif crossed_dn and r > 30:
            d = -1.0
        else:
            return None
        return AlphaSignal(self.alpha_id, pair, d * 0.6, 0.55, "15m", 9.0, self.family,
                           True, True, {"rsi": float(r)})


class AlphaWhaleFlow(AlphaBase):
    """NeoCortex V3 ``MarketCortex.whale_imbalance`` as an order-flow alpha."""

    alpha_id = "alpha_neo_whale_flow"
    family = "volume"
    is_experimental = True

    def compute(self, ohlc, features, orderbook=None, pair=""):
        ratio = features.get("whale_imbalance")
        if ratio is None or orderbook is None:
            return None
        skew = float(np.log(max(ratio, 1e-9)))
        if abs(skew) < 0.2:
            return None
        return AlphaSignal(self.alpha_id, pair, float(np.tanh(skew)), float(min(0.9, 0.4 + abs(skew) / 4)),
                           "1m", 6.0 * abs(skew), self.family, True, True, {"imbalance": ratio})


MERGED_ALPHAS = [AlphaHurstFourier, AlphaFractalMomentum, AlphaMACross, AlphaWhaleFlow]
