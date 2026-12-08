"""Monte-Carlo stress of paper position sizing under a daily loss limit (job #5750).

Paper only, read-only on a krakenbot journal. Complements ``paper_drawdown`` (the live circuit breaker) and
``mc_sizing`` (sizing without a day cap): trade returns are bootstrapped with replacement, grouped into days,
and each simulated day stops trading once equity is down ``limit`` from that day's opening equity.
A trade return is the journal ``PAPER_EXIT`` pnl divided by the entry notional (``qty * entry`` of the
preceding ``EXIT_SIGNAL`` for the same pair); position size ``f`` scales it to a fraction of equity.
Trades are drawn independently, so losing-streak clustering is not modelled.
"""

from __future__ import annotations

import argparse
import json
import math
import random
from collections.abc import Sequence


def load_returns(path: str) -> tuple[list[float], float]:
    """(per-trade returns on notional, days spanned) from a journal; malformed lines are skipped."""
    sig: dict[str, float] = {}
    rets: list[float] = []
    stamps: list[float] = []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            if '"EXIT_SIGNAL"' not in line and '"PAPER_EXIT"' not in line:
                continue
            try:
                d = json.loads(line)
                ev, pair = d.get("event"), str(d.get("pair", ""))
                if ev == "EXIT_SIGNAL":
                    notional = float(d["qty"]) * float(d["entry"])
                    if math.isfinite(notional) and notional > 0:
                        sig[pair] = notional
                elif ev == "PAPER_EXIT" and pair in sig:
                    r = float(d["pnl"]) / sig.pop(pair)
                    if math.isfinite(r):
                        rets.append(r)
                        stamps.append(float(d["ts"]))
            except (ValueError, KeyError, TypeError):
                continue
    days = max((max(stamps) - min(stamps)) / 86400.0, 1.0) if stamps else 0.0
    return rets, days


def simulate(returns: Sequence[float], f: float, limit: float | None, trades_per_day: int = 3, days: int = 30,
             n_paths: int = 2000, seed: int = 7, ruin: float = 0.5) -> dict:
    """Bootstrap ``n_paths`` paths of ``days`` days; ``limit`` None disables the daily cap."""
    if not returns:
        raise ValueError("returns must not be empty")
    if not 0 <= f <= 2 or trades_per_day < 1 or days < 1 or n_paths < 1:
        raise ValueError("need 0 <= f <= 2, trades_per_day >= 1, days >= 1, n_paths >= 1")
    if limit is not None and not 0 < limit < 1:
        raise ValueError("limit must be in (0, 1) or None")
    rng = random.Random(seed)
    finals, dds = [], []
    halted = day_count = ruined = 0
    for _ in range(n_paths):
        eq, peak, dd, hit = 1.0, 1.0, 0.0, False
        for _d in range(days):
            day_open = eq
            day_count += 1
            for _t in range(trades_per_day):
                if limit is not None and (day_open - eq) / day_open >= limit:
                    halted += 1
                    break
                eq *= max(1 + f * rng.choice(returns), 0.0)
                peak = max(peak, eq)
                dd = max(dd, 1 - eq / peak)
                hit = hit or eq < ruin
        finals.append(eq)
        dds.append(dd)
        ruined += hit
    finals.sort()
    return {"mean_final": sum(finals) / n_paths, "median_final": finals[n_paths // 2],
            "p5_final": finals[int(0.05 * n_paths)], "ruin_frac": ruined / n_paths,
            "mean_max_drawdown": sum(dds) / n_paths, "halted_day_frac": halted / day_count}


def sweep(returns: Sequence[float], fractions: Sequence[float], limits: Sequence[float | None], **kw) -> list[dict]:
    rows = []
    for f in fractions:
        for lim in limits:
            rows.append({"f": f, "limit": lim, **simulate(returns, f, lim, **kw)})
    return rows


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Daily-loss-limit Monte-Carlo (job #5750).")
    ap.add_argument("journal")
    ap.add_argument("--fractions", default="0.5,1,2")
    ap.add_argument("--limits", default="none,0.05,0.02")
    ap.add_argument("--paths", type=int, default=2000)
    a = ap.parse_args(argv)
    rets, span = load_returns(a.journal)
    if not rets:
        print(json.dumps({"error": "no paired exits in journal"}))
        return 1
    tpd = max(1, round(len(rets) / span))
    lims = [None if x == "none" else float(x) for x in a.limits.split(",")]
    rows = sweep(rets, [float(x) for x in a.fractions.split(",")], lims, trades_per_day=tpd, n_paths=a.paths)
    print(json.dumps({"trades": len(rets), "days_spanned": round(span, 2), "trades_per_day": tpd,
                      "mean_return": sum(rets) / len(rets), "rows": rows}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
