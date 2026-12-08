"""Threshold-band rebalancing simulator for paper position sizing (jobs #5988/#6194).

Paper only, read-only on cached OHLC CSVs. A paper account holds one asset plus cash and wants the
asset at ``target`` weight. After every bar the asset weight is checked; if it has drifted more than
``band`` from ``target`` the account trades back to ``target`` and pays ``fee`` on the notional
traded (``band = 0`` rebalances on any drift, ``band = inf`` never rebalances). Bars are processed
at the close. The start is a fee-free purchase of ``target`` weight at the first close.

``simulate`` returns final value (start 1.0), rebalance count, fees paid and the fee-free
never-rebalance value for comparison.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
from collections.abc import Sequence
from pathlib import Path


def simulate(closes: Sequence[float], target: float = 0.5, band: float = 0.05, fee: float = 0.0026) -> dict:
    if not 0 < target < 1:
        raise ValueError("target must be in (0, 1)")
    if band < 0 or fee < 0:
        raise ValueError("band and fee must be >= 0")
    if len(closes) < 2 or any(c <= 0 for c in closes):
        raise ValueError("need at least two positive closes")
    cash = 1.0 - target
    units = target / closes[0]
    held_units = units  # never-rebalance comparison, no fees
    rebalances, fees = 0, 0.0
    for p in closes[1:]:
        value = cash + units * p
        w = units * p / value
        if abs(w - target) > band:
            delta = (target - w) * value          # + buy notional, - sell notional
            cost = fee * abs(delta)
            cash -= delta + cost  # a buy spends delta + cost; a sell (delta < 0) receives |delta| - cost
            units += delta / p
            fees += cost
            rebalances += 1
    last = closes[-1]
    return {"final_value": cash + units * last, "rebalances": rebalances, "fees": fees,
            "never_rebalance_value": (1.0 - target) + held_units * last}


def load_closes(path: str | Path) -> list[float]:
    out: list[float] = []
    with open(path, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            try:
                x = float(row["close"])
            except (KeyError, TypeError, ValueError):
                continue
            if math.isfinite(x) and x > 0:
                out.append(x)
    return out


DEFAULT_BANDS = (0.0, 0.02, 0.05, 0.10, 0.20, math.inf)


def sweep(paths: Sequence[str | Path], bands: Sequence[float] = DEFAULT_BANDS, target: float = 0.5,
          fee: float = 0.0026) -> dict:
    series = [c for c in (load_closes(p) for p in paths) if len(c) > 40]
    out = {}
    for b in bands:
        rs = [simulate(c, target, b, fee) for c in series]
        n = len(rs)
        out["inf" if math.isinf(b) else f"{b:g}"] = {
            "files": n, "mean_final": sum(r["final_value"] for r in rs) / n,
            "mean_rebalances": sum(r["rebalances"] for r in rs) / n,
            "mean_fees": sum(r["fees"] for r in rs) / n,
            "beat_never_rebalance": sum(r["final_value"] > r["never_rebalance_value"] for r in rs)}
    return out


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Rebalancing-band sweep on Kraken bars (job #5988).")
    ap.add_argument("csv", nargs="+", help="Kraken OHLC CSVs (read-only)")
    ap.add_argument("--target", type=float, default=0.5)
    ap.add_argument("--fee", type=float, default=0.0026)
    a = ap.parse_args(argv)
    print(json.dumps(sweep(a.csv, target=a.target, fee=a.fee), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
