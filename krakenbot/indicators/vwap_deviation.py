"""VWAP deviation indicator for the paper krakenbot evolve population (job #2702).

PAPER ONLY. Pure functions over price/volume series: no network, no keys, no
order paths. The evolve runner can use the output as a candidate feature.

Definitions, per bar ``i`` with a rolling window of ``window`` bars:

* rolling VWAP      ``v_i = sum(p*q) / sum(q)`` over the last ``window`` bars
* deviation         ``d_i = (p_i - v_i) / v_i``
* deviation z-score ``z_i = (d_i - mean(d)) / stdev(d)`` over the last
  ``z_window`` defined deviations (population stdev)

Bars are warm-up (``None``) until the window is full; a window with zero total
volume, or a non-positive VWAP, also yields ``None``.
"""

from __future__ import annotations

import math
from collections import deque
from collections.abc import Sequence

# Kraken OHLC row layout used by krakenbot/evolve/data.py:
# [time, open, high, low, close, vwap, volume, count]
_HIGH, _LOW, _CLOSE, _VOLUME = 2, 3, 4, 6


def typical_prices_from_ohlc(rows: Sequence[Sequence[float]]) -> tuple[list[float], list[float]]:
    """Return (typical price, volume) series from Kraken OHLC rows."""
    prices = [(float(r[_HIGH]) + float(r[_LOW]) + float(r[_CLOSE])) / 3.0 for r in rows]
    volumes = [float(r[_VOLUME]) for r in rows]
    return prices, volumes


def _check(prices: Sequence[float], volumes: Sequence[float], window: int) -> None:
    if len(prices) != len(volumes):
        raise ValueError("prices and volumes must have the same length")
    if window < 1:
        raise ValueError("window must be >= 1")
    for q in volumes:
        if q < 0 or math.isnan(q):
            raise ValueError("volumes must be non-negative numbers")


def rolling_vwap(prices: Sequence[float], volumes: Sequence[float], window: int) -> list[float | None]:
    """Rolling VWAP over ``window`` bars (O(n), recomputed sums each step)."""
    _check(prices, volumes, window)
    out: list[float | None] = []
    buf: deque[tuple[float, float]] = deque()
    for p, q in zip(prices, volumes):
        buf.append((float(p), float(q)))
        if len(buf) > window:
            buf.popleft()
        if len(buf) < window:
            out.append(None)
            continue
        # Recompute from the buffer instead of a running sum so long series do
        # not accumulate floating-point drift; window sizes are small.
        sum_q = math.fsum(b[1] for b in buf)
        if sum_q <= 0.0:
            out.append(None)
            continue
        out.append(math.fsum(b[0] * b[1] for b in buf) / sum_q)
    return out


def vwap_deviation(prices: Sequence[float], volumes: Sequence[float], window: int = 20) -> list[float | None]:
    """Fractional deviation of price from its rolling VWAP."""
    out: list[float | None] = []
    for p, v in zip(prices, rolling_vwap(prices, volumes, window)):
        out.append(None if v is None or v <= 0.0 else (float(p) - v) / v)
    return out


def deviation_zscore(deviations: Sequence[float | None], z_window: int = 50) -> list[float | None]:
    """Z-score of each deviation against the last ``z_window`` defined ones.

    ``None`` inputs pass through and are not counted. A flat window (zero
    stdev) yields 0.0.
    """
    if z_window < 2:
        raise ValueError("z_window must be >= 2")
    out: list[float | None] = []
    buf: deque[float] = deque(maxlen=z_window)
    for d in deviations:
        if d is None:
            out.append(None)
            continue
        buf.append(d)
        if len(buf) < z_window:
            out.append(None)
            continue
        mean = math.fsum(buf) / len(buf)
        var = math.fsum((x - mean) ** 2 for x in buf) / len(buf)
        sd = math.sqrt(var)
        out.append(0.0 if sd <= 1e-15 else (d - mean) / sd)
    return out


def mean_reversion_signal(z: float | None, entry_z: float = 2.0) -> int:
    """Paper signal: +1 (price stretched below VWAP), -1 (above), 0 otherwise."""
    if entry_z <= 0:
        raise ValueError("entry_z must be > 0")
    if z is None:
        return 0
    if z <= -entry_z:
        return 1
    if z >= entry_z:
        return -1
    return 0


def feature_vector(prices: Sequence[float], volumes: Sequence[float], window: int = 20,
                   z_window: int = 50, entry_z: float = 2.0) -> dict[str, list]:
    """All series at once, keyed for the evolve feature table."""
    dev = vwap_deviation(prices, volumes, window)
    z = deviation_zscore(dev, z_window)
    return {
        "vwap": rolling_vwap(prices, volumes, window),
        "vwap_dev": dev,
        "vwap_dev_z": z,
        "vwap_dev_signal": [mean_reversion_signal(x, entry_z) for x in z],
    }
