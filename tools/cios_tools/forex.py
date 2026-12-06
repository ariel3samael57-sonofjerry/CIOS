"""cios_tools.forex
Utility module for read‑only OANDA candle fetch and simple sweep.
Credentials are loaded from a local ``.env`` file (key=value) at import
time and stored only in ``os.environ``.  No secret is ever printed.
"""

import os
import json
import urllib.request
from urllib.parse import urlencode


def _load_env(path: str = ".env") -> None:
    """Load ``KEY=VALUE`` pairs from *path* into ``os.environ`` if not already set."""
    try:
        with open(path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                if "=" not in line:
                    continue
                key, val = line.split("=", 1)
                os.environ.setdefault(key.strip(), val.strip())
    except FileNotFoundError:
        # Silently ignore missing .env – CI environment may provide vars directly.
        pass


_load_env()


def fetch_candles(
    symbol: str,
    granularity: str = "M5",
    count: int = 100,
    practice: bool = True,
) -> dict:
    """
    Retrieve candle data for *symbol* from OANDA.

    Parameters
    ----------
    symbol: str
        Instrument identifier, e.g. ``EUR_USD``.
    granularity: str
        Candle granularity (OANDA spec), default ``M5``.
    count: int
        Number of candles to request, default ``100``.
    practice: bool
        Use the practice endpoint when True (default).  No live trading.

    Returns
    -------
    dict
        Parsed JSON response from OANDA.
    """
    token = os.getenv("OANDA_API_KEY")
    account_id = os.getenv("OANDA_ACCOUNT_ID")
    if not token or not account_id:
        raise RuntimeError("OANDA credentials not found in environment")

    base = (
        "https://api-fxpractice.oanda.com/v3"
        if practice
        else "https://api-fxtrade.oanda.com/v3"
    )
    endpoint = f"/instruments/{symbol}/candles"
    query = urlencode({"granularity": granularity, "count": count})
    url = f"{base}{endpoint}?{query}"

    req = urllib.request.Request(url)
    req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req) as resp:
        data = resp.read().decode("utf-8")
        return json.loads(data)


def sweep_forex(
    symbols: list[str],
    granularity: str = "M5",
    count: int = 100,
    practice: bool = True,
) -> dict:
    """Fetch candles for each symbol in *symbols*.

    Returns a dict mapping symbol -> parsed candle response. A symbol
    whose fetch raises is mapped to an ``{"error": ...}`` entry so one
    bad instrument does not abort the whole sweep. Read-only; practice
    endpoint by default.
    """
    results: dict = {}
    for symbol in symbols:
        try:
            results[symbol] = fetch_candles(
                symbol, granularity=granularity, count=count, practice=practice
            )
        except Exception as exc:  # keep sweeping the remaining symbols
            results[symbol] = {"error": str(exc)}
    return results
