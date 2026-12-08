"""Session-based volatility of the FX majors (job #5373, paper study only).

Read-only on the cached OANDA H1 candles (``times``, ``high``, ``low``, UTC).
Per pair, the mean hourly high-low range in pips is computed for each UTC
hour of the weekday (Mon-Fri), then grouped into sessions:

  asian 00-08, london 08-13, overlap 13-17 (London/New York), ny 17-21,
  late 21-24

``share`` is the session's fraction of the average weekday range summed over
its hours (uniform activity would give hours/24). The study also checks
consistency: ranks of the sessions in the first vs second half of the data.
Nothing here trades or touches the live forexbot.
"""

from __future__ import annotations

import argparse
import json
import math
from collections.abc import Mapping, Sequence
from datetime import datetime
from pathlib import Path

SESSIONS: tuple[tuple[str, int, int], ...] = (
    ("asian", 0, 8), ("london", 8, 13), ("overlap", 13, 17), ("ny", 17, 21), ("late", 21, 24),
)


def pip_size(pair: str) -> float:
    return 0.01 if pair.endswith("JPY") else 0.0001


def session_of_hour(hour: int) -> str:
    for name, a, b in SESSIONS:
        if a <= hour < b:
            return name
    raise ValueError(f"hour out of range: {hour}")


def hourly_ranges(series: Mapping, pair: str) -> list[tuple[str, int, float]]:
    """``(iso time, hour, range in pips)`` for weekday bars with valid data."""
    out = []
    pip = pip_size(pair)
    for t, h, lo in zip(series["times"], series["high"], series["low"], strict=True):
        if not (math.isfinite(h) and math.isfinite(lo)) or h < lo or lo <= 0:
            continue
        dt = datetime.fromisoformat(t[:19])
        if dt.weekday() >= 5:
            continue
        out.append((t, dt.hour, (h - lo) / pip))
    return out


def by_hour(rows: Sequence[tuple[str, int, float]]) -> dict[int, float]:
    sums: dict[int, list[float]] = {}
    for _, hr, r in rows:
        sums.setdefault(hr, []).append(r)
    return {hr: sum(v) / len(v) for hr, v in sorted(sums.items())}


def session_shares(hours: Mapping[int, float]) -> dict[str, float]:
    total = sum(hours.values())
    if total <= 0:
        raise ValueError("no range data")
    return {name: sum(hours.get(h, 0.0) for h in range(a, b)) / total for name, a, b in SESSIONS}


def per_hour_intensity(hours: Mapping[int, float]) -> dict[str, float]:
    """Mean range per hour of each session relative to the all-hours mean."""
    mean_all = sum(hours.values()) / len(hours)
    return {name: (sum(hours[h] for h in range(a, b) if h in hours)
                   / max(1, sum(1 for h in range(a, b) if h in hours))) / mean_all
            for name, a, b in SESSIONS}


def study(candles: Mapping) -> dict:
    pairs_out = {}
    pooled_first: dict[str, list[float]] = {n: [] for n, _, _ in SESSIONS}
    pooled_second: dict[str, list[float]] = {n: [] for n, _, _ in SESSIONS}
    pooled_all: dict[str, list[float]] = {n: [] for n, _, _ in SESSIONS}
    for pair, series in sorted(candles["pairs"].items()):
        rows = hourly_ranges(series, pair)
        if len(rows) < 48:
            continue
        mid = rows[len(rows) // 2][0]
        first = [r for r in rows if r[0] < mid]
        second = [r for r in rows if r[0] >= mid]
        inten = per_hour_intensity(by_hour(rows))
        i1, i2 = per_hour_intensity(by_hour(first)), per_hour_intensity(by_hour(second))
        pairs_out[pair] = {
            "bars": len(rows),
            "mean_range_pips": sum(r[2] for r in rows) / len(rows),
            "share": session_shares(by_hour(rows)),
            "intensity": inten,
            "busiest_hour_utc": max(by_hour(rows).items(), key=lambda kv: kv[1])[0],
        }
        for n in inten:
            pooled_all[n].append(inten[n])
            pooled_first[n].append(i1[n])
            pooled_second[n].append(i2[n])
    def avg(d):
        return {n: sum(v) / len(v) for n, v in d.items() if v}
    return {
        "pairs": pairs_out,
        "pooled_intensity": avg(pooled_all),
        "first_half_intensity": avg(pooled_first),
        "second_half_intensity": avg(pooled_second),
    }


def load(path: str | Path) -> dict:
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("candles", help="candles-h1-long.json (read-only)")
    a = ap.parse_args(argv)
    print(json.dumps(study(load(a.candles)), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
