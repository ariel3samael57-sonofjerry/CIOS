"""Minimal Kraken REST client (from ``kraken_price_predictor.KrakenAPI``).

Adds what the Kraken Alpha INTEGRATION.md expects from the live framework:
a persistent, strictly increasing nonce file and a request timeout. Private
endpoints are read-only here (balance). Uses ``requests`` lazily.
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import os
import time
import urllib.parse
from pathlib import Path
from typing import Any, Dict, Optional

API_URL = "https://api.kraken.com"


def sign(urlpath: str, data: Dict[str, Any], secret_b64: str) -> str:
    """Kraken API-Sign: HMAC-SHA512(path + SHA256(nonce + postdata), b64decode(secret))."""
    postdata = urllib.parse.urlencode(data)
    message = urlpath.encode() + hashlib.sha256((str(data["nonce"]) + postdata).encode()).digest()
    mac = hmac.new(base64.b64decode(secret_b64), message, hashlib.sha512)
    return base64.b64encode(mac.digest()).decode()


class NonceStore:
    def __init__(self, path: str | os.PathLike):
        self.path = Path(path)

    def next(self) -> int:
        last = int(self.path.read_text().strip() or 0) if self.path.exists() else 0
        n = max(int(time.time() * 1000), last + 1)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(str(n))
        return n


class KrakenREST:
    def __init__(self, api_key: Optional[str] = None, api_secret: Optional[str] = None,
                 nonce_path: str = "data/kraken.nonce", timeout: float = 15.0):
        self.api_key = api_key or os.environ.get("KRAKEN_API_KEY")
        self.api_secret = api_secret or os.environ.get("KRAKEN_API_SECRET")
        self.nonce = NonceStore(nonce_path)
        self.timeout = timeout

    def _http(self):
        import requests  # lazy

        return requests

    def public(self, method: str, **params) -> Dict[str, Any]:
        r = self._http().get(f"{API_URL}/0/public/{method}", params=params, timeout=self.timeout)
        return r.json()

    def private(self, method: str, **params) -> Dict[str, Any]:
        if not (self.api_key and self.api_secret):
            raise RuntimeError("KRAKEN_API_KEY / KRAKEN_API_SECRET not set")
        path = f"/0/private/{method}"
        data = {"nonce": self.nonce.next(), **params}
        headers = {"API-Key": self.api_key, "API-Sign": sign(path, data, self.api_secret)}
        r = self._http().post(API_URL + path, headers=headers, data=data, timeout=self.timeout)
        return r.json()

    def ticker(self, pair: str) -> Dict[str, Any]:
        return self.public("Ticker", pair=pair)

    def ohlc(self, pair: str, interval: int = 1) -> Dict[str, Any]:
        return self.public("OHLC", pair=pair, interval=interval)

    def balance(self) -> Dict[str, Any]:
        return self.private("Balance")
