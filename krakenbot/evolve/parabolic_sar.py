"""Parabolic SAR indicator and trade simulation for paper krakenbot (jobs #5403/#2537).

Paper only, read-only on cached OHLC. ``psar`` is Wilder's stop-and-reverse
(acceleration factor ``af_start`` .. ``af_max`` in ``af_step`` increments; the SAR
never enters the prior two bars' range). ``psar_trade_returns`` goes long on a
flip to an uptrend and exits on the flip back, with the fee charged per side,
the same accounting as ``wf_stability.sma_trade_returns`` so the two compare.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
from collections.abc import Sequence


def psar(highs: Sequence[float], lows: Sequence[float], af_start: float = 0.02,
         af_step: float = 0.02, af_max: float = 0.2) -> list[tuple[float, int]]:
    """Per bar ``(sar, trend)`` with trend +1 (SAR below price) or -1 (SAR above)."""
    n = len(highs)
    if n != len(lows):
        raise ValueError("highs and lows must have the same length")
    if n < 2:
        raise ValueError("need at least 2 bars")
    if not 0 < af_start <= af_max:
        raise ValueError("need 0 < af_start <= af_max")
    up = highs[1] + lows[1] >= highs[0] + lows[0]
    sar = lows[0] if up else highs[0]
    ep = highs[0] if up else lows[0]
    af = af_start
    out = [(sar, 1 if up else -1)]
    for i in range(1, n):
        nxt = sar + af * (ep - sar)
        if up:
            nxt = min(nxt, lows[i - 1], lows[i - 2] if i >= 2 else lows[i - 1])
            if lows[i] < nxt:
                up, nxt, ep, af = False, ep, lows[i], af_start
            elif highs[i] > ep:
                ep, af = highs[i], min(af + af_step, af_max)
        else:
            nxt = max(nxt, highs[i - 1], highs[i - 2] if i >= 2 else highs[i - 1])
            if highs[i] > nxt:
                up, nxt, ep, af = True, ep, highs[i], af_start
            elif lows[i] < ep:
                ep, af = lows[i], min(af + af_step, af_max)
        sar = nxt
        out.append((sar, 1 if up else -1))
    return out


def psar_trade_returns(highs: Sequence[float], lows: Sequence[float], closes: Sequence[float],
                       fee: float = 0.0026, **kw) -> list[float]:
    """Net returns of long-only trades: in on a flip up, out on the flip down."""
    st = psar(highs, lows, **kw)
    rets: list[float] = []
    entry = None
    for i in range(1, len(closes)):
        if entry is None and st[i][1] == 1 and st[i - 1][1] == -1:
            entry = closes[i]
        elif entry is not None and st[i][1] == -1:
            rets.append(closes[i] * (1 - fee) / (entry * (1 + fee)) - 1)
            entry = None
    if entry is not None:
        rets.append(closes[-1] * (1 - fee) / (entry * (1 + fee)) - 1)
    return rets


def load_hlc(path: str) -> tuple[list[float], list[float], list[float]]:
    h, l, c = [], [], []
    with open(path, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            try:
                hi, lo, cl = float(row["high"]), float(row["low"]), float(row["close"])
            except (KeyError, TypeError, ValueError):
                continue
            if all(math.isfinite(x) and x > 0 for x in (hi, lo, cl)) and hi >= lo:
                h.append(hi)
                l.append(lo)
                c.append(cl)
    return h, l, c


def compare(paths: Sequence[str], fee: float = 0.0026) -> dict:
    """Pooled per-trade stats: Parabolic SAR vs SMA 10/30 crossover on the same files."""
    from krakenbot.evolve.wf_stability import sma_trade_returns

    pooled = {"psar": [], "sma_10_30": []}
    for p in paths:
        h, l, c = load_hlc(p)
        if len(c) < 40:
            continue
        pooled["psar"] += psar_trade_returns(h, l, c, fee)
        pooled["sma_10_30"] += sma_trade_returns(c, 10, 30, fee)
    out = {"files": len(paths), "fee": fee}
    for k, r in pooled.items():
        n = len(r)
        out[k] = {"trades": n, "mean_net": sum(r) / n if n else 0.0,
                  "win_rate": sum(1 for x in r if x > 0) / n if n else 0.0}
    return out


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Parabolic SAR vs SMA crossover on Kraken OHLC (jobs #5403/#2537).")
    ap.add_argument("csv", nargs="+", help="Kraken OHLC CSVs (read-only)")
    a = ap.parse_args(argv)
    print(json.dumps(compare(a.csv), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
