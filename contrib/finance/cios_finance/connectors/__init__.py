"""Market connectors. Exchange SDKs (ccxt, MetaTrader5) load lazily."""

from .base import MarketData  # noqa: F401
from .synthetic import SyntheticMarket  # noqa: F401
