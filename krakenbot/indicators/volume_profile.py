"""Session-based volume profile indicator for paper krakenbot (job #2716).

PAPER ONLY. Pure functions: no network, no keys, no order paths.

Bars are grouped into fixed-length sessions (UTC days by default). Inside a
session each bar's volume is spread evenly over the price bins its
[low, high] range touches. From the per-bin volume we derive:

* POC  - point of control: the bin with the most volume (ties -> lower price)
* VAH / VAL - value area high/low: starting at the POC, repeatedly add the
  adjacent bin (above or below) with more volume until the area holds at
  least ``value_area`` (default 70 %) of session volume. Ties extend upward.

Prices returned are bin centres. Input rows use the Kraken OHLC layout from
krakenbot/evolve/data.py: [time, open, high, low, close, vwap, volume, count].
"""

from __future__ import annotations

import math
from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field

_TIME, _HIGH, _LOW, _VOLUME = 0, 2, 3, 6
DAY_SECONDS = 86_400


@dataclass(frozen=True)
class SessionProfile:
    session_start: int
    bin_size: float
    total_volume: float
    poc: float
    vah: float
    val: float
    bins: dict[int, float] = field(repr=False)

    def price_of(self, index: int) -> float:
        return (index + 0.5) * self.bin_size

    def position(self, price: float) -> int:
        """+1 above the value area, -1 below, 0 inside (paper signal input)."""
        if price > self.vah + self.bin_size / 2:
            return 1
        if price < self.val - self.bin_size / 2:
            return -1
        return 0


def session_start(ts: float, session_seconds: int = DAY_SECONDS, offset_seconds: int = 0) -> int:
    """Start (epoch seconds) of the session containing ``ts``."""
    if session_seconds <= 0:
        raise ValueError("session_seconds must be > 0")
    return int(((int(ts) - offset_seconds) // session_seconds) * session_seconds + offset_seconds)


def _bin_index(price: float, bin_size: float) -> int:
    return math.floor(price / bin_size)


def build_bins(rows: Iterable[Sequence[float]], bin_size: float) -> dict[int, float]:
    """Volume per price bin; each bar's volume split evenly over its bins."""
    if not bin_size > 0:
        raise ValueError("bin_size must be > 0")
    bins: dict[int, float] = {}
    for r in rows:
        hi, lo, vol = float(r[_HIGH]), float(r[_LOW]), float(r[_VOLUME])
        if vol < 0 or math.isnan(vol):
            raise ValueError("volume must be a non-negative number")
        if hi < lo:
            raise ValueError("high must be >= low")
        if vol == 0:
            continue
        a, b = _bin_index(lo, bin_size), _bin_index(hi, bin_size)
        share = vol / (b - a + 1)
        for i in range(a, b + 1):
            bins[i] = bins.get(i, 0.0) + share
    return bins


def value_area(bins: dict[int, float], fraction: float = 0.70) -> tuple[int, int, int]:
    """Return (poc, val, vah) bin indices for a non-empty profile."""
    if not 0 < fraction <= 1:
        raise ValueError("fraction must be in (0, 1]")
    if not bins:
        raise ValueError("empty profile")
    total = math.fsum(bins.values())
    poc = min(bins, key=lambda i: (-bins[i], i))
    lo = hi = poc
    acc = bins[poc]
    lo_edge, hi_edge = min(bins), max(bins)
    target = fraction * total - 1e-12 * total
    while acc < target and (lo > lo_edge or hi < hi_edge):
        up = bins.get(hi + 1, 0.0) if hi < hi_edge else -1.0
        down = bins.get(lo - 1, 0.0) if lo > lo_edge else -1.0
        if up >= down:
            hi += 1
            acc += max(up, 0.0)
        else:
            lo -= 1
            acc += down
    return poc, lo, hi


def session_profiles(rows: Sequence[Sequence[float]], bin_size: float,
                     session_seconds: int = DAY_SECONDS, offset_seconds: int = 0,
                     fraction: float = 0.70) -> list[SessionProfile]:
    """One profile per session that has volume, in time order."""
    groups: dict[int, list[Sequence[float]]] = {}
    for r in rows:
        groups.setdefault(session_start(r[_TIME], session_seconds, offset_seconds), []).append(r)
    out: list[SessionProfile] = []
    for start in sorted(groups):
        bins = build_bins(groups[start], bin_size)
        if not bins:
            continue
        poc, lo, hi = value_area(bins, fraction)
        out.append(SessionProfile(
            session_start=start,
            bin_size=bin_size,
            total_volume=math.fsum(bins.values()),
            poc=(poc + 0.5) * bin_size,
            vah=(hi + 0.5) * bin_size,
            val=(lo + 0.5) * bin_size,
            bins=dict(sorted(bins.items())),
        ))
    return out


def prior_session_levels(rows: Sequence[Sequence[float]], bin_size: float,
                         session_seconds: int = DAY_SECONDS, offset_seconds: int = 0,
                         fraction: float = 0.70) -> list[tuple[float, float, float] | None]:
    """Per bar, the (poc, val, vah) of the previous completed session.

    Uses only earlier sessions, so it is safe for walk-forward backtests (no
    look-ahead). ``None`` until a completed session exists.
    """
    profiles = {p.session_start: p for p in session_profiles(rows, bin_size, session_seconds,
                                                             offset_seconds, fraction)}
    starts = sorted(profiles)
    out: list[tuple[float, float, float] | None] = []
    for r in rows:
        s = session_start(r[_TIME], session_seconds, offset_seconds)
        prev = [x for x in starts if x < s]
        if not prev:
            out.append(None)
            continue
        p = profiles[prev[-1]]
        out.append((p.poc, p.val, p.vah))
    return out
