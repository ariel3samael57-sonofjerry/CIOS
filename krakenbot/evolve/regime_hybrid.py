"""Regime-switched breakout / mean-reversion hybrid for paper testing (jobs #4741/#5455).

Paper only, read-only on cached Kraken OHLC CSVs. Kaufman's efficiency ratio ``ER`` (net move over
``n`` bars divided by the sum of absolute bar moves, 0 = pure chop, 1 = straight line) labels the
regime *using bars up to and including the signal bar*. The hybrid trades:

* trending (``ER >= er_hi``):  breakout - long when the close exceeds the prior ``donch`` high,
  exit when it falls below the prior ``donch`` low
* choppy (``ER <= er_lo``):    mean reversion - long when the ``z_n`` z-score <= -``z_in``, exit when it
  rises to ``z_out`` or later than ``max_hold`` bars
* otherwise flat

``always_breakout`` and ``always_meanrev`` run the same rules without the regime gate so the value of
switching is visible. Long only, fills at the signal bar close, ``fee`` per side.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
from collections.abc import Sequence
from pathlib import Path


def efficiency_ratio(closes: Sequence[float], n: int = 20) -> list[float | None]:
    if n < 1:
        raise ValueError("n must be >= 1")
    out: list[float | None] = [None] * len(closes)
    for i in range(n, len(closes)):
        path = sum(abs(closes[j] - closes[j - 1]) for j in range(i - n + 1, i + 1))
        out[i] = abs(closes[i] - closes[i - n]) / path if path > 0 else 0.0
    return out


def zscore(closes: Sequence[float], n: int = 20) -> list[float | None]:
    if n < 2:
        raise ValueError("n must be >= 2")
    out: list[float | None] = [None] * len(closes)
    for i in range(n - 1, len(closes)):
        w = closes[i - n + 1:i + 1]
        m = sum(w) / n
        sd = math.sqrt(sum((x - m) ** 2 for x in w) / n)
        out[i] = (closes[i] - m) / sd if sd > 0 else 0.0
    return out


def run(closes: Sequence[float], mode: str = "hybrid", n: int = 20, er_hi: float = 0.3, er_lo: float = 0.15,
        donch: int = 20, z_in: float = 2.0, z_out: float = 0.0, max_hold: int = 24, fee: float = 0.0026) -> list[float]:
    """Net returns of the long-only trades for ``mode`` in hybrid / breakout / meanrev."""
    if mode not in ("hybrid", "breakout", "meanrev"):
        raise ValueError("mode must be hybrid, breakout or meanrev")
    if not 0 <= er_lo <= er_hi <= 1 or donch < 1 or max_hold < 1 or fee < 0:
        raise ValueError("need 0 <= er_lo <= er_hi <= 1, donch >= 1, max_hold >= 1, fee >= 0")
    er, z = efficiency_ratio(closes, n), zscore(closes, n)
    rets: list[float] = []
    pos = None   # (entry price, entry bar, kind)
    for i in range(max(n, donch), len(closes)):
        c = closes[i]
        e = er[i] if er[i] is not None else 0.0
        hi, lo = max(closes[i - donch:i]), min(closes[i - donch:i])
        trending = mode == "breakout" or (mode == "hybrid" and e >= er_hi)
        choppy = mode == "meanrev" or (mode == "hybrid" and e <= er_lo)
        if pos is None:
            if trending and c > hi:
                pos = (c, i, "b")
            elif choppy and z[i] is not None and z[i] <= -z_in:
                pos = (c, i, "m")
        else:
            entry, bar, kind = pos
            if (kind == "b" and c < lo) or (kind == "m" and ((z[i] is not None and z[i] >= z_out) or i - bar >= max_hold)):
                rets.append(c * (1 - fee) / (entry * (1 + fee)) - 1)
                pos = None
    if pos is not None:
        rets.append(closes[-1] * (1 - fee) / (pos[0] * (1 + fee)) - 1)
    return rets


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


def compare(paths: Sequence[str | Path], **kw) -> dict:
    series = [c for c in (load_closes(p) for p in paths) if len(c) > 100]
    out = {}
    for mode in ("breakout", "meanrev", "hybrid"):
        rs = [r for c in series for r in run(c, mode, **kw)]
        out[mode] = {"trades": len(rs), "mean": sum(rs) / len(rs) if rs else None,
                     "win_rate": sum(r > 0 for r in rs) / len(rs) if rs else None}
    return out


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Regime-switched breakout / mean-reversion hybrid (job #4741).")
    ap.add_argument("csv", nargs="+", help="Kraken OHLC CSVs (read-only)")
    ap.add_argument("--er-hi", type=float, default=0.3)
    ap.add_argument("--er-lo", type=float, default=0.15)
    a = ap.parse_args(argv)
    print(json.dumps(compare(a.csv, er_hi=a.er_hi, er_lo=a.er_lo), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
