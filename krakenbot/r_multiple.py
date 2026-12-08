"""R-multiple distribution tracker for paper krakenbot trades (job #5345).

Paper only, read-only on the paper journal. Each closed paper trade
(``PAPER_EXIT``) is matched to the open ``PAPER_POSITION`` of the same pair
that precedes it. The risk unit R is one ATR at entry, in cash:
``R = atr_value * qty`` (both recorded in the journal at entry), and a trade's
R-multiple is ``pnl / R`` with the journal's own ``pnl``. One ATR is a stated
convention, not the bot's actual stop distance; exits with no matching entry in
the journal (or with no usable ATR) are counted as ``unmatched`` and left out.
"""

from __future__ import annotations

import argparse
import json
import statistics
from collections.abc import Sequence


def load_r_multiples(path: str) -> tuple[list[float], int]:
    """Return (R-multiples in exit order, number of unmatched exits)."""
    opens: dict[str, list[dict]] = {}
    r_values, unmatched = [], 0
    events = []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            try:
                ev = json.loads(line)
            except ValueError:
                continue
            if ev.get("event") in ("PAPER_POSITION", "PAPER_EXIT"):
                events.append(ev)
    events.sort(key=lambda e: float(e.get("ts", 0.0)))
    for ev in events:
        pair = ev.get("pair")
        if ev["event"] == "PAPER_POSITION":
            opens.setdefault(pair, []).append(ev)
            continue
        pnl = ev.get("pnl")
        pos = opens.get(pair)
        if not pos or not isinstance(pnl, (int, float)):
            unmatched += 1
            continue
        entry = pos.pop(0)
        risk = (entry.get("atr_value") or 0.0) * (entry.get("qty") or 0.0)
        if risk <= 0:
            unmatched += 1
            continue
        r_values.append(float(pnl) / risk)
    return r_values, unmatched


def percentile(sorted_vals: Sequence[float], q: float) -> float:
    """Linear-interpolated percentile of an already sorted list, q in [0, 1]."""
    if not sorted_vals:
        raise ValueError("empty")
    pos = q * (len(sorted_vals) - 1)
    lo = int(pos)
    hi = min(lo + 1, len(sorted_vals) - 1)
    return sorted_vals[lo] + (sorted_vals[hi] - sorted_vals[lo]) * (pos - lo)


def histogram(values: Sequence[float], width: float = 0.5) -> dict[str, int]:
    """Counts per half-open bin [k*width, (k+1)*width), keyed by the bin's lower edge."""
    counts: dict[float, int] = {}
    for v in values:
        k = int(v // width) * width
        counts[k] = counts.get(k, 0) + 1
    return {f"{k:.2f}": counts[k] for k in sorted(counts)}


def summarise(r: Sequence[float], unmatched: int = 0, width: float = 0.5) -> dict:
    if not r:
        return {"trades": 0, "unmatched": unmatched}
    s = sorted(r)
    wins = [x for x in r if x > 0]
    losses = [x for x in r if x < 0]
    return {
        "trades": len(r),
        "unmatched": unmatched,
        "expectancy_r": statistics.fmean(r),
        "median_r": statistics.median(r),
        "win_rate": len(wins) / len(r),
        "avg_win_r": statistics.fmean(wins) if wins else 0.0,
        "avg_loss_r": statistics.fmean(losses) if losses else 0.0,
        "p10": percentile(s, 0.10),
        "p90": percentile(s, 0.90),
        "min_r": s[0],
        "max_r": s[-1],
        "histogram": histogram(r, width),
    }


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="R-multiple distribution of paper trades (job #5345).")
    ap.add_argument("journal", help="paper journal.jsonl (read-only)")
    ap.add_argument("--bin", type=float, default=0.5, help="histogram bin width in R")
    args = ap.parse_args(argv)
    r, unmatched = load_r_multiples(args.journal)
    print(json.dumps(summarise(r, unmatched, args.bin), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
