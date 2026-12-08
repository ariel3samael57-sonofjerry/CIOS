"""Session-based risk cap simulator for paper krakenbot (job #4649).

Paper only: replays closed paper trades, never places orders and never
touches live state. Read-only on the journal.

Each trade is assigned to one UTC trading session (Asian 00-08, London
08-13, New York 13-21, off-hours 21-24; the London/NY overlap counts as
New York, the later-opening session). Within each UTC day, each session
has its own loss cap: once the session's realized PnL for that day is at
or below ``-cap``, later trades in that session and day are skipped.
An optional ``max_trades`` caps the number of trades per session-day.

``simulate`` compares the capped run with the uncapped baseline (total
PnL, max drawdown, trades kept and skipped, per-session breakdown).
"""

from __future__ import annotations

import argparse
import json
import math
from collections.abc import Iterable, Sequence
from dataclasses import dataclass

DAY_SECONDS = 86400

# (name, start hour UTC inclusive, end hour UTC exclusive); first match wins.
SESSIONS: tuple[tuple[str, int, int], ...] = (
    ("asian", 0, 8),
    ("london", 8, 13),
    ("ny", 13, 21),
    ("off", 21, 24),
)


@dataclass(frozen=True)
class Trade:
    ts: float       # exit time, unix seconds UTC
    pnl: float      # realized PnL in quote currency
    pair: str = ""


def session_of(ts: float) -> str:
    """Name of the UTC session that ``ts`` falls in."""
    if not math.isfinite(ts):
        raise ValueError("timestamp must be finite")
    hour = int((ts % DAY_SECONDS) // 3600)
    for name, start, end in SESSIONS:
        if start <= hour < end:
            return name
    raise AssertionError("unreachable: sessions cover 0-24")


def _stats(pnls: Sequence[float]) -> dict:
    equity = peak = max_dd = 0.0
    for p in pnls:
        equity += p
        peak = max(peak, equity)
        max_dd = max(max_dd, peak - equity)
    wins = sum(1 for p in pnls if p > 0)
    return {
        "trades": len(pnls),
        "total_pnl": equity,
        "max_drawdown": max_dd,
        "win_rate": wins / len(pnls) if pnls else 0.0,
    }


def simulate(trades: Iterable[Trade], cap: float,
             max_trades: int | None = None) -> dict:
    """Replay ``trades`` in time order with a per-session daily loss cap."""
    if not (cap > 0 and math.isfinite(cap)):
        raise ValueError("cap must be a positive finite number")
    if max_trades is not None and max_trades < 1:
        raise ValueError("max_trades must be >= 1")
    ordered = sorted(trades, key=lambda t: t.ts)
    for t in ordered:
        if not math.isfinite(t.pnl):
            raise ValueError("trade pnl must be finite")
    day_pnl: dict[tuple[int, str], float] = {}
    day_count: dict[tuple[int, str], int] = {}
    kept: list[Trade] = []
    skipped: list[Trade] = []
    for t in ordered:
        key = (int(t.ts // DAY_SECONDS), session_of(t.ts))
        blocked = day_pnl.get(key, 0.0) <= -cap
        if max_trades is not None and day_count.get(key, 0) >= max_trades:
            blocked = True
        if blocked:
            skipped.append(t)
            continue
        kept.append(t)
        day_pnl[key] = day_pnl.get(key, 0.0) + t.pnl
        day_count[key] = day_count.get(key, 0) + 1
    per_session = {}
    for name, _, _ in SESSIONS:
        k = [t.pnl for t in kept if session_of(t.ts) == name]
        s = [t.pnl for t in skipped if session_of(t.ts) == name]
        if k or s:
            per_session[name] = {"kept": len(k), "skipped": len(s),
                                 "kept_pnl": sum(k), "skipped_pnl": sum(s)}
    return {
        "cap": cap,
        "max_trades": max_trades,
        "baseline": _stats([t.pnl for t in ordered]),
        "capped": _stats([t.pnl for t in kept]),
        "skipped": len(skipped),
        "skipped_pnl": sum(t.pnl for t in skipped),
        "per_session": per_session,
    }


def load_journal(path: str) -> list[Trade]:
    """Closed paper trades (``PAPER_EXIT`` events) from a krakenbot journal.

    Uses the recorded ``pnl`` field as-is; malformed lines are skipped.
    """
    out: list[Trade] = []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            if '"PAPER_EXIT"' not in line:
                continue
            try:
                d = json.loads(line)
                if d.get("event") != "PAPER_EXIT":
                    continue
                t = Trade(float(d["ts"]), float(d["pnl"]), str(d.get("pair", "")))
            except (ValueError, KeyError, TypeError):
                continue
            if math.isfinite(t.ts) and math.isfinite(t.pnl):
                out.append(t)
    return out


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("journal", help="krakenbot journal.jsonl (read-only)")
    ap.add_argument("--caps", default="10,25,50,100",
                    help="comma-separated per-session daily loss caps")
    ap.add_argument("--max-trades", type=int, default=None)
    a = ap.parse_args(argv)
    trades = load_journal(a.journal)
    caps = [float(x) for x in a.caps.split(",") if x.strip()]
    report = {"trades_loaded": len(trades),
              "runs": [simulate(trades, c, a.max_trades) for c in caps]}
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
