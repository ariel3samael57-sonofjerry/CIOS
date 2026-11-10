"""Optional Prometheus gauges (GQS V1 exposed ``ai_confidence`` on :8000).

No-op unless ``prometheus_client`` is installed and ``start()`` is called.
"""

from __future__ import annotations

_gauge = None


def start(port: int = 8000) -> bool:
    global _gauge
    try:
        from prometheus_client import Gauge, start_http_server
    except ImportError:
        return False
    start_http_server(port)
    _gauge = Gauge("cios_finance_confidence", "Ensemble confidence per pair", ["pair"])
    return True


def set_confidence(pair: str, value: float) -> None:
    if _gauge is not None:
        _gauge.labels(pair=pair).set(value)
