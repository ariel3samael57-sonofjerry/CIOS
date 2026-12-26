"""Scan-and-signal loop. Live exchange orders stay off unless EXECUTE_ORDERS is set."""

import time
import traceback
from collections import defaultdict

from .execution import Execution
from .journal import Journal
from .market import feat, ohlc
from .risk import entry, should_exit
from .scanner import pairs
from .strategies import ensemble, experimental_shadow
from .paper_worker import run_paper


def run(api, c, journal=None, once=False):
    j = journal or Journal()
    execute = bool(getattr(c, "execute_orders", False))
    if (not c.live) or (not execute):
        # Paper mode: virtual balance, persisted positions, sealed champion.
        return run_paper(api, c, j, once=once)
    # ---- Live path below is unchanged from the reviewed 1.0.0 upgrade. ----
    ex = Execution(api, c, j, execute_orders=execute)
    j.event("START", live=c.live, execute_orders=execute)
    # pair -> {qty, entry, peak, cl_ord_id}
    positions = {}
    cooldown_until = {}
    start_equity = None
    day_key = None
    day_equity = None

    def reset_day(now, equity):
        nonlocal day_key, day_equity
        key = int(now // 86400)
        if day_key != key:
            day_key = key
            day_equity = equity
        return day_equity

    while True:
        try:
            bal = api.private("Balance")
            usd = float(bal.get("ZUSD", bal.get("USD", "0")) or 0)
            now = time.time()
            if start_equity is None:
                start_equity = usd
            equity_base = reset_day(now, usd) or usd or 1.0
            daily_pnl = (usd - equity_base) / equity_base if equity_base else 0.0

            # Manage exits first (paper marks; live exits still require EXECUTE_ORDERS).
            for pair, pos in list(positions.items()):
                try:
                    rows = ohlc(api, pair, 5)
                    features = feat(rows)
                    if not features:
                        continue
                    price = features["price"]
                    pos["peak"] = max(pos.get("peak", pos["entry"]), price)
                    reason = should_exit(pos["entry"], price, pos["peak"], c)
                    if reason:
                        j.event(
                            "EXIT_SIGNAL",
                            pair=pair,
                            reason=reason,
                            price=price,
                            entry=pos["entry"],
                            qty=pos["qty"],
                        )
                        # Paper close. A live sell path is intentionally not auto-enabled.
                        del positions[pair]
                        cooldown_until[pair] = now + getattr(c, "cooldown", 300)
                except Exception as e:
                    j.event("PAIR_ERROR", pair=pair, error=type(e).__name__)

            for p in pairs(api):
                try:
                    if p in positions:
                        continue
                    if now < cooldown_until.get(p, 0):
                        continue
                    a, b = feat(ohlc(api, p, 5)), feat(ohlc(api, p, 15))
                    if not a or not b:
                        continue
                    score, why = ensemble(a, b)
                    shadow = experimental_shadow(a, b)
                    if score < c.min_conf:
                        j.event("OPPORTUNITY_REJECTED", pair=p, score=score, reasons=why)
                        continue
                    gate = entry(
                        usd,
                        a["price"],
                        score,
                        c,
                        open_positions=len(positions),
                        daily_pnl=daily_pnl,
                    )
                    if not gate.ok:
                        j.event("RISK_REJECTED", pair=p, score=score, reason=gate.reason)
                        continue
                    j.event("SIGNAL", pair=p, score=score, qty=gate.qty, reasons=why, shadow=shadow)
                    result = ex.buy(p, gate.qty)
                    if result.get("state") in {"PAPER_FILLED", "SUBMITTED"}:
                        fill_price = a["price"]
                        positions[p] = {
                            "qty": gate.qty,
                            "entry": fill_price,
                            "peak": fill_price,
                            "cl_ord_id": result.get("cl_ord_id"),
                            "state": result.get("state"),
                        }
                        cooldown_until[p] = now + getattr(c, "cooldown", 300)
                except Exception as e:
                    # Log the error class only, not a raw payload that might echo request data.
                    j.event("PAIR_ERROR", pair=p, error=type(e).__name__)
            if once:
                return
            time.sleep(c.poll)
        except Exception as e:
            j.event("WORKER_ERROR", error=type(e).__name__, trace=traceback.format_exc())
            if once:
                return
            time.sleep(max(c.poll, 30))
