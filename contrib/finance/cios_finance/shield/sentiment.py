"""News sentiment shield.

Merges GQS V1 ``RiskShield.scan_headlines``, GQS V3 ``RiskShield``
(blacklist below -0.4; it used ``np`` without importing it), GQS V4
``ShieldV4.validate_news`` (emergency stop on negative > 0.95) and
NeoCortex V3 ``SentimentGuard.is_safe``.

Every original built a FinBERT pipeline in ``__init__``, which downloads a
model. Here the default backend is a small offline keyword scorer and
FinBERT (``backend="finbert"``) loads only on first use. The originals fed
hard-coded headlines ("Market stabilizes after FED announcement"); a real
news feed must be wired in (NEWS_API_KEY / FINNHUB_API_KEY /
ALPHA_VANTAGE_KEY in .env.example).
"""

from __future__ import annotations

import time
from typing import Iterable, Optional

_NEG = {"crash", "hack", "hacked", "exploit", "bankrupt", "bankruptcy", "fraud", "halt",
        "halted", "delist", "delisting", "lawsuit", "ban", "banned", "insolvent", "plunge",
        "default", "sec charges", "collapse", "liquidation"}
_POS = {"surge", "rally", "approval", "approved", "adoption", "record high", "upgrade",
        "partnership", "bullish", "stabilizes", "inflows"}


class KeywordSentiment:
    """Offline scorer with the FinBERT output shape: [{label, score}]."""

    def __call__(self, texts: Iterable[str]) -> list[dict]:
        out = []
        for text in texts:
            t = text.lower()
            neg = sum(w in t for w in _NEG)
            pos = sum(w in t for w in _POS)
            if neg > pos:
                out.append({"label": "negative", "score": min(0.99, 0.6 + 0.2 * neg)})
            elif pos > neg:
                out.append({"label": "positive", "score": min(0.99, 0.6 + 0.2 * pos)})
            else:
                out.append({"label": "neutral", "score": 0.5})
        return out


def _finbert():
    from transformers import pipeline  # lazy; downloads ProsusAI/finbert once

    return pipeline("sentiment-analysis", model="ProsusAI/finbert")


class SentimentShield:
    def __init__(self, backend: str = "keyword", panic_score: float = -0.4,
                 emergency_confidence: float = 0.95, blacklist_hours: float = 24.0):
        self.backend = backend
        self.panic_score = panic_score
        self.emergency_confidence = emergency_confidence
        self.blacklist_seconds = blacklist_hours * 3600
        self.blacklist: dict[str, float] = {}
        self.emergency_stop = False
        self._nlp = None

    @classmethod
    def from_config(cls, config: dict) -> "SentimentShield":
        c = config.get("shield", {})
        return cls(c.get("backend", "keyword"), c.get("panic_score", -0.4),
                   c.get("emergency_confidence", 0.95), c.get("blacklist_hours", 24))

    @property
    def nlp(self):
        if self._nlp is None:
            self._nlp = _finbert() if self.backend == "finbert" else KeywordSentiment()
        return self._nlp

    def score(self, headlines: Iterable[str]) -> float:
        """Mean of +1 / -1 / 0 per headline (GQS V3). 0.0 when empty."""
        items = [h for h in headlines if h]
        if not items:
            return 0.0
        res = self.nlp(items)
        vals = [1 if r["label"] == "positive" else -1 if r["label"] == "negative" else 0 for r in res]
        return sum(vals) / len(vals)

    def is_safe(self, headlines: Iterable[str]) -> bool:
        """GQS V1 / NeoCortex: block when net sentiment is negative."""
        return self.score(headlines) >= 0

    def validate_news(self, text: Optional[str]) -> bool:
        """GQS V4: trip the emergency stop on one high-confidence negative."""
        if not text:
            return True
        r = self.nlp([text])[0]
        if r["label"] == "negative" and r["score"] > self.emergency_confidence:
            self.emergency_stop = True
            return False
        return True

    def update_blacklist(self, symbol: str, score: float, now: float | None = None) -> bool:
        if score < self.panic_score:
            self.blacklist[symbol] = time.time() if now is None else now
            return True
        return False

    def is_blacklisted(self, symbol: str, now: float | None = None) -> bool:
        ts = self.blacklist.get(symbol)
        if ts is None:
            return False
        now = time.time() if now is None else now
        if now - ts > self.blacklist_seconds:
            del self.blacklist[symbol]
            return False
        return True
