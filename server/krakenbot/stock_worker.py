"""Paper stock-trading worker (PAPER ONLY; xStocks arm of krakenbot).

Mirrors paper_worker.run_paper's lifecycle on Kraken tokenized equities:
signal -> entry gates (market window, liquidity, confidence, signal
filter, risk, expectancy, sizing, correlation) -> paper maker fill ->
ATR stop/target + trail management -> exit recording. Separate ledger
(data/stock_paper_state.json), separate journal, separate stats file;
the crypto book is untouched.

Venue facts (verified 2026-12-01): xStock pairs need
asset_class=tokenized_asset on public endpoints; Kraken Pro xStock fees
are 0.000% maker / 0.080% taker (entry tier) and are modeled as such.
Signal timeframes adapt to equities: 60m/240m ensemble features, ATR
from daily bars (14) for sizing and entry-time stop/target levels.
Entries only Mon-Fri 04:00-20:00 ET (watchlist-configurable); exit
management runs whenever the ticker is live. News hook is wired but
inert in v1 (webintel is crypto-keyed; technicals only).

This module never imports Execution and never calls a private endpoint;
the CLI hands it a PaperGuard-wrapped client regardless.
"""

from __future__ import annotations

import dataclasses
import json
import os
import sys
import time
from pathlib import Path

from . import __version__ as BOT_VERSION
from . import indicators as ind
from .journal import Journal
from .market import feat
from .news_signal import apply_to_score
from .paper_policy import (
    PaperPolicy,
    atr_snapshot,
    load_params,
    open_drawdown_blocked,
)
from .paperbook import PaperBook, qualify_maker_fill
from .risk import entry as risk_entry
from .signal_filter import SignalFilter
from .strategies import ensemble, experimental_shadow

sys.path.insert(0, os.environ.get("CIOS_STOCKS_ROOT", "/root/cios/stocks"))
import xstocks as xs  # noqa: E402

STOCK_TAKER_FEE = 0.0008   # Kraken Pro xStocks entry tier
STOCK_MAKER_FEE = 0.0
URGENT_EXITS = frozenset({
    "catastrophic_stop", "unarmed_stop", "unarmed_time_stop", "time_stop",
    "portfolio_kill", "atr_stop", "delisted",
})

STOCK_POLICY_DEFAULTS = {
    "atr_period": 14,
    "atr_interval": 1440,        # daily ATR (equity swing geometry)
    "atr_stop_mult": 1.5,
    "atr_target_mult": 3.0,
    "risk_pct": 0.01,
    "max_total_exposure": 0.60,
    "max_corr_positions": 5,
    "min_notional_frac": 0.01,   # dust-reject (rule D, 2026-12-05)
    "catastrophic_stop": 0.10,
    "unarmed_stop": 0.04,
    "unarmed_max_hold_s": 48 * 3600,
    "max_hold_s": 240 * 3600,    # 10 days
    "trail": 0.01,
    "min_net_profit": 0.002,
    "arm_buffer": 0.002,
    "slippage": 0.0005,
    "expectancy_min_exits": 3,
    "expectancy_cooldown_s": 7 * 86400,
}

STOCK_FILTER_DEFAULTS = {
    "atr_min": 0.0012,           # 60m ATR% floor (equities move slower)
    "range_min": 0.006,
    "mom15_min": 0.003,          # applied to the 240m momentum feature
    "loss_cooldown": 4 * 3600,
    "streak": 3,
    "streak_pause": 3600,
    "pair_n": 3,
    "pair_pause": 48 * 3600,
    "rsi_overbought": 75.0,
    "bb_overbought": 1.0,
    "block_hours_et": [],        # entry window is the market-hours gate
}

NEUTRAL_FNG = {"value": 50, "classification": "Neutral", "source": "stocks-v1"}


def stock_fee(liquidity="taker"):
    return STOCK_MAKER_FEE if liquidity == "maker" else STOCK_TAKER_FEE


def stock_config(c):
    """Config copy with stock-arm hard limits (crypto config untouched)."""
    return dataclasses.replace(
        c, taker_fee=STOCK_TAKER_FEE, max_positions=8, max_spread=0.005,
        min_conf=0.62, daily_loss=0.03, max_pos=0.20, risk=0.01,
        cooldown=1800, live=False, execute_orders=False,
    )


def _write_json(path, obj):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(obj, indent=1, sort_keys=True))
    os.replace(tmp, path)


def _mins_of(universe):
    return {p: {"ordermin": float(r.get("ordermin") or 0),
                "costmin": float(r.get("costmin") or 0),
                "lot_decimals": int(r.get("lot_decimals") or 8)}
            for p, r in (universe or {}).items()}


class StockData:
    """OHLC/Ticker access over the bot's paced public client + CSV cache."""

    def __init__(self, api):
        self.api = api
        self._bar_ts = {}

    def tickers(self, pairs):
        return xs.fetch_tickers(_ClientAdapter(self.api), pairs)

    def bars(self, pair, interval, ttl_s, now=None):
        now = time.time() if now is None else float(now)
        key = (pair, int(interval))
        rows = xs.load_bars(pair, interval)
        fresh_enough = rows and (now - self._bar_ts.get(key, 0.0)) < ttl_s
        if fresh_enough:
            return rows
        try:
            res = self.api.public(
                "OHLC", {"pair": pair, "interval": int(interval),
                         "asset_class": xs.ASSET_CLASS})
            k = next(k for k in res if k != "last")
            rows = xs.merge_bars(rows, res[k], interval, now)
            xs.save_bars(pair, interval, rows)
            self._bar_ts[key] = now
        except Exception:
            pass
        return rows


class _ClientAdapter:
    """Give xs.fetch_tickers a .public() that injects asset_class."""

    def __init__(self, api):
        self.api = api

    def public(self, method, params=None):
        params = dict(params or {})
        params.setdefault("asset_class", xs.ASSET_CLASS)
        return self.api.public(method, params)


def write_stock_stats(path, book, prices, now=None):
    now = time.time() if now is None else float(now)
    unreal = 0.0
    open_pos = []
    for pair, pos in sorted(book.positions.items()):
        px = prices.get(pair) or pos.get("mark") or pos["entry"]
        u = pos["qty"] * px - pos["cost"]
        unreal += u
        open_pos.append({
            "pair": pair, "qty": pos["qty"], "entry": pos["entry"],
            "mark": px, "cost": round(pos["cost"], 2),
            "unrealized": round(u, 2),
            "atr_stop_px": (pos.get("policy") or {}).get("atr_stop_px"),
            "atr_target_px": (pos.get("policy") or {}).get("atr_target_px"),
        })
    equity = book.cash + sum(p["qty"] * (prices.get(p_) or p.get("mark") or p["entry"])
                             for p_, p in book.positions.items())
    stats = {
        "source": "krakenbot-stocks",
        "paper_only": True,
        "live_trading": False,
        "cash": round(book.cash, 2),
        "start_cash": book.start_cash,
        "fees": round(book.fees, 2),
        "realized": round(book.realized, 2),
        "unrealized": round(unreal, 2),
        "equity": round(equity, 2),
        "pnl_vs_start": round(equity - book.start_cash, 2),
        "trades": book.trades,
        "wins": book.wins,
        "win_rate": round(100.0 * book.wins / book.trades, 1) if book.trades else 0.0,
        "open_positions": open_pos,
        "updated": now,
        "bot": "krakenbot-stocks",
    }
    _write_json(Path(path), stats)
    return stats


def run_stocks(api, c, journal=None, once=False):
    root = Path(os.environ.get("KRAKEN_DIR", "/root/cios/krakenbot")) / "data"
    j = journal or Journal(str(root / "stock_journal.jsonl"))
    scfg = stock_config(c)
    state_dir = Path(os.environ.get("CIOS_STATE", "/root/cios/state"))
    stats_path = state_dir / "krakenbot-stocks-stats.json"
    poll = int(os.environ.get("STOCK_POLL_SECONDS", "120"))

    universe = xs.load_universe()
    wl = xs.load_watchlist()
    if not universe:
        try:
            universe = xs.sync_universe(xs.PublicClient())["pairs"]
        except Exception as e:
            j.event("UNIVERSE_SYNC_ERROR", error=type(e).__name__)
    policy = PaperPolicy(scfg, params=dict(STOCK_POLICY_DEFAULTS),
                         mins=_mins_of(universe))
    sfilter = SignalFilter(params=dict(STOCK_FILTER_DEFAULTS),
                           state_path=root / "stock_signal_filter_state.json")
    book = PaperBook(root / "stock_paper_state.json",
                     start_cash=float(os.environ.get("STOCK_START_USD", "100000")))
    data = StockData(api)
    params_path = root / "stock_params.json"
    params_id, params_mtime, min_conf = "default", None, float(scfg.min_conf)

    def reload_params():
        nonlocal params_id, params_mtime, min_conf
        pid, fp, pp, mt = load_params(params_path)
        if mt is None or mt == params_mtime:
            return
        params_mtime = mt
        sfilter.p.update(fp)
        policy.p.update(pp)
        params_id = pid
        try:
            blob = json.loads(params_path.read_text())
            if blob.get("min_conf") is not None:
                min_conf = float(blob["min_conf"])
        except Exception:
            pass
        j.event("STOCK_PARAMS_LOADED", id=pid, signal_filter=fp, policy=pp,
                min_conf=min_conf)

    reload_params()
    peak_equity = book.equity()
    kill_until = 0.0
    cooldown_until = {}
    day_key, day_equity = None, None
    uni_mtime = None

    j.event("START", live=False, execute_orders=False, mode="stock-paper",
            version=BOT_VERSION, params=params_id,
            universe_n=len(universe),
            eligible_n=len(xs.eligible_pairs(universe, wl)),
            paper_cash=round(book.cash, 2), paper_equity=round(book.equity(), 2),
            restored_positions=sorted(book.positions),
            entry_window_et=wl.get("entry_window_et"),
            overnight_entries=wl.get("overnight_entries"),
            overnight_window_et=wl.get("overnight_window_et"),
            fees={"maker": STOCK_MAKER_FEE, "taker": STOCK_TAKER_FEE})

    while True:
        try:
            now = time.time()
            # Pick up daily universe syncs without a restart.
            try:
                mt = xs.UNIVERSE_PATH.stat().st_mtime
                if uni_mtime is None or mt != uni_mtime:
                    uni_mtime = mt
                    fresh = xs.load_universe()
                    if fresh:
                        universe = fresh
                        policy.mins = _mins_of(universe)
                        wl = xs.load_watchlist()
            except OSError:
                pass

            try:
                tick = data.tickers(sorted(universe))
            except Exception as e:
                j.event("TICKER_ERROR", error=type(e).__name__)
                if once:
                    return
                time.sleep(poll)
                continue
            prices = {}
            for pair, row in tick.items():
                px = xs.last_price(row)
                if px:
                    prices[pair] = px
                    sp = xs.spread_frac(row)
                    if sp is not None:
                        policy.slip_map[pair] = xs.median_spread_slippage(sp)

            # ---- exit management (runs whenever the ticker is live) ----
            for pair, pos in list(book.positions.items()):
                try:
                    rec = universe.get(pair)
                    price = prices.get(pair)
                    if price is None:
                        continue
                    book.mark(pair, price)
                    if rec is None or rec.get("status") != "online":
                        reason = "delisted"
                    else:
                        reason = policy.exit_reason(
                            pair, pos["entry"], price, pos["peak"],
                            now - float(pos.get("ts") or now), pos=pos,
                            exit_fee=STOCK_TAKER_FEE)
                        if reason and reason not in URGENT_EXITS:
                            reason = policy.exit_reason(
                                pair, pos["entry"], price, pos["peak"],
                                now - float(pos.get("ts") or now), pos=pos,
                                exit_fee=STOCK_MAKER_FEE) or reason
                    if reason:
                        cost = float(pos.get("cost") or 0.0)
                        liq = "taker" if reason in URGENT_EXITS else "maker"
                        fill_px, exit_fee = price, stock_fee(liq)
                        if liq == "maker":
                            ok, mx, _ = qualify_maker_fill("sell", price, price, None)
                            if ok:
                                fill_px = mx
                            else:
                                liq, exit_fee = "taker", STOCK_TAKER_FEE
                        j.event("EXIT_SIGNAL", pair=pair, reason=reason, price=price,
                                entry=pos["entry"], qty=pos["qty"], liquidity=liq)
                        res = book.sell(pair, fill_px, exit_fee)
                        j.event("PAPER_EXIT", pair=pair, reason=reason, pnl=res["pnl"],
                                fee=res["fee"], cash=round(book.cash, 4), liquidity=liq)
                        cooldown_until[pair] = now + scfg.cooldown
                        if res:
                            sfilter.record_exit(pair, res["pnl"], now)
                            if cost > 0:
                                policy.record_exit(pair, res["pnl"] / cost, ts=now)
                except Exception as e:
                    j.event("PAIR_ERROR", pair=pair, error=type(e).__name__)
            book.save()

            reload_params()
            equity = book.equity()
            peak_equity = max(peak_equity, equity)
            if book.positions and peak_equity > 0 and \
                    (peak_equity - equity) / peak_equity >= policy.p["portfolio_kill"]:
                j.event("PORTFOLIO_KILL", equity=round(equity, 2), peak=round(peak_equity, 2))
                for kp in list(book.positions):
                    kpos = book.positions[kp]
                    px = float(kpos.get("mark") or kpos["entry"])
                    kres = book.sell(kp, px, STOCK_TAKER_FEE)
                    if kres:
                        j.event("PAPER_EXIT", pair=kp, reason="portfolio_kill",
                                pnl=kres["pnl"], fee=kres["fee"],
                                cash=round(book.cash, 4))
                        sfilter.record_exit(kp, kres["pnl"], now)
                kill_until = now + policy.p["kill_pause_s"]
                equity = peak_equity = book.equity()
            key = int(now // 86400)
            if day_key != key:
                day_key, day_equity = key, equity
            daily_pnl = (equity - day_equity) / day_equity if day_equity else 0.0

            # ---- entries (US extended session only) ----
            if xs.entry_window_open(now, wl) and now >= kill_until:
                ranked = sorted(universe, key=lambda p: -xs.notional_24h(tick.get(p)))
                for p in ranked:
                    try:
                        if p in book.positions or now < cooldown_until.get(p, 0):
                            continue
                        row = tick.get(p)
                        ok, why_liq = xs.liquidity_ok(p, row, wl, universe, now=now)
                        if not ok:
                            continue
                        price = prices.get(p)
                        if not price:
                            continue
                        rows60 = data.bars(p, 60, ttl_s=300, now=now)
                        rows240 = data.bars(p, 240, ttl_s=900, now=now)
                        a, b = feat(rows60), feat(rows240)
                        if not a or not b:
                            continue
                        sc, why = ensemble(a, b)
                        shadow = experimental_shadow(a, b, rows=rows60, fng=NEUTRAL_FNG)
                        # News hook: inert in v1 (no stock news snapshot).
                        news_adj = 0.0
                        try:
                            sc, news_adj, _ns, why = apply_to_score(sc, why, None, p)
                        except Exception:
                            news_adj = 0.0
                        if sc < min_conf:
                            j.event("OPPORTUNITY_REJECTED", pair=p, score=sc,
                                    reasons=why, news_adj=news_adj or None)
                            continue
                        blocked = sfilter.check(p, a, b, ind.compute(rows60),
                                                now=now, score=sc, reasons=why,
                                                fng=NEUTRAL_FNG)
                        if blocked:
                            j.event("FILTER_REJECTED", pair=p, score=sc,
                                    reason=blocked, reasons=why)
                            continue
                        if open_drawdown_blocked(book.positions, policy):
                            j.event("RISK_REJECTED", pair=p, score=sc,
                                    reason="open_drawdown")
                            continue
                        spread = xs.spread_frac(row)
                        gate = risk_entry(book.cash, price, sc, scfg,
                                          open_positions=len(book.positions),
                                          daily_pnl=daily_pnl, spread=spread)
                        if not gate.ok:
                            j.event("RISK_REJECTED", pair=p, score=sc,
                                    reason=gate.reason, shadow=shadow)
                            continue
                        if not policy.expectancy_ok(p, now=now):
                            j.event("EXPECTANCY_REJECTED", pair=p, score=sc,
                                    reason="net_expectancy_negative")
                            continue
                        rows_d = data.bars(p, 1440, ttl_s=3600, now=now)
                        atr_value = ind.atr(rows_d, int(policy.p["atr_period"]))
                        total_notional = sum(
                            float(v["qty"]) * float(v.get("mark") or v["entry"])
                            for v in book.positions.values())
                        exposure = sum(
                            float(v["qty"]) * float(v.get("mark") or v["entry"])
                            for k, v in book.positions.items() if k == p)
                        qty, why_size = policy.size(
                            p, price, book.cash, book.equity(),
                            exposure=exposure, score=sc, atr_value=atr_value,
                            total_exposure=total_notional)
                        if qty <= 0:
                            j.event("RISK_REJECTED", pair=p, score=sc, reason=why_size)
                            continue
                        corr_ok, corr_why = policy.corr_guard_ok(
                            len(book.positions), total_notional, qty * price,
                            book.equity())
                        if not corr_ok:
                            j.event("RISK_REJECTED", pair=p, score=sc, reason=corr_why)
                            continue
                        if spread is not None and spread >= 0:
                            limit_px = price * (1 - float(spread) / 2.0)
                        else:
                            limit_px = price
                        ok, fill_px, liq = qualify_maker_fill("buy", limit_px, price, spread)
                        if not ok:
                            j.event("PAPER_MAKER_UNFILLED", pair=p, score=sc,
                                    limit=limit_px, market=price)
                            continue
                        entry_fee = stock_fee(liq)
                        j.event("SIGNAL", pair=p, score=sc, qty=qty, reasons=why,
                                shadow=shadow, params=params_id, liquidity=liq,
                                news_adj=news_adj or None, atr_value=atr_value,
                                atr_pct=(atr_value / price) if atr_value else None,
                                notional_24h=round(xs.notional_24h(row), 2),
                                spread=spread)
                        snap = atr_snapshot(policy.p, fill_px, atr_value)
                        if book.buy(p, qty, fill_px, entry_fee, None,
                                    policy=snap, liquidity=liq):
                            j.event("PAPER_POSITION", pair=p, qty=qty, entry=fill_px,
                                    cash=round(book.cash, 4), liquidity=liq,
                                    fee=entry_fee, atr_value=atr_value,
                                    atr_pct=(atr_value / fill_px) if atr_value else None,
                                    atr_stop_px=snap.get("atr_stop_px"),
                                    atr_target_px=snap.get("atr_target_px"))
                            cooldown_until[p] = now + scfg.cooldown
                        else:
                            j.event("PAPER_REJECTED_CASH", pair=p, qty=qty)
                    except Exception as e:
                        j.event("PAIR_ERROR", pair=p, error=type(e).__name__)

            write_stock_stats(stats_path, book, prices, now=now)
            if once:
                return
            time.sleep(poll)
        except Exception as e:
            import traceback

            j.event("WORKER_ERROR", error=type(e).__name__,
                    trace=traceback.format_exc())
            if once:
                return
            time.sleep(max(poll, 30))
