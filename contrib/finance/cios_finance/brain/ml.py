"""Supervised direction classifier.

Merges GQS V1 ``AI_Brain`` (GradientBoosting), GQS V2 ``AI_Brain_V2``
(RandomForest + win-rate/RR for Kelly), GQS V3 ``AIBrain.ml_predict`` and
``kraken_ai_bot.KrakenAIBot.train_adaptive_ai`` (fee-aware target).

Fixes against the originals:
* V3 imported ``scikit_learn.ensemble`` (no such module); sklearn is used.
* V1/V2/V3 fit on the last row whose label used ``shift(-1)`` of a future
  bar that does not exist yet (label leak). Rows without a future bar are
  dropped before fitting.
* The target is "next ``horizon`` bars return beats round-trip fees", as in
  kraken_ai_bot, instead of "next close is higher".
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from ..features.indicators import macd, rsi


class MissingDependency(RuntimeError):
    """Raised when an optional ML dependency is not installed."""


def _sklearn_model(kind: str):
    try:
        from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
    except ImportError as exc:  # pragma: no cover - depends on extras
        raise MissingDependency("pip install -r requirements-extras.txt (scikit-learn)") from exc
    if kind == "rf":
        return RandomForestClassifier(n_estimators=100, random_state=42)
    return GradientBoostingClassifier(random_state=42)


def make_frame(df: pd.DataFrame) -> pd.DataFrame:
    close = df["close"].astype(float)
    out = pd.DataFrame(index=df.index)
    out["rsi"] = rsi(close)
    out["macd"] = macd(close)["macd"]
    out["volatility"] = (df["high"] - df["low"]).astype(float)
    out["volume"] = df["volume"].astype(float)
    return out


class DirectionClassifier:
    FEATURES = ["rsi", "macd", "volatility", "volume"]

    def __init__(self, kind: str = "gb", fee_rate: float = 0.003, horizon: int = 3,
                 rr_ratio: float = 2.0):
        self.kind = kind
        self.fee_rate = fee_rate
        self.horizon = horizon
        self.rr_ratio = rr_ratio
        self.model = None

    def _xy(self, df: pd.DataFrame):
        feats = make_frame(df)
        close = df["close"].astype(float)
        fwd = close.shift(-self.horizon) / close - 1
        feats["target"] = (fwd > 2 * self.fee_rate).astype(float)
        feats.loc[fwd.isna(), "target"] = np.nan
        feats = feats.dropna()
        return feats[self.FEATURES].to_numpy(), feats["target"].astype(int).to_numpy()

    def fit(self, frames: list[pd.DataFrame]) -> "DirectionClassifier":
        xs, ys = [], []
        for df in frames:
            if df is None or len(df) < 40:
                continue
            x, y = self._xy(df)
            xs.append(x)
            ys.append(y)
        if not xs:
            raise ValueError("not enough history to train")
        x, y = np.vstack(xs), np.concatenate(ys)
        if len(set(y.tolist())) < 2:
            raise ValueError("training target has a single class")
        self.model = _sklearn_model(self.kind)
        self.model.fit(x, y)
        return self

    def predict(self, df: pd.DataFrame) -> dict:
        """Return ``signal`` (1 up / 0 not), ``win_rate`` and ``rr`` (GQS V2 shape)."""
        if self.model is None:
            raise RuntimeError("call fit() first")
        row = make_frame(df)[self.FEATURES].dropna().tail(1).to_numpy()
        if row.size == 0:
            return {"signal": 0, "win_rate": 0.0, "rr": self.rr_ratio}
        prob_up = float(self.model.predict_proba(row)[0][-1])
        return {"signal": int(prob_up > 0.5), "win_rate": prob_up, "rr": self.rr_ratio}
