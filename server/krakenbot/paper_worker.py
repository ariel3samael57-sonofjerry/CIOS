"""Paper-mode worker loop (PAPER ONLY; never used when live+execute are on).

Differences from the 1.0.0 loop:
- Sizing uses a virtual paper balance (PaperBook), not the real Kraken balance;
  paper fills reduce it and paper exits add proceeds back (fees included).
- Open paper positions are persisted to data/paper_state.json and restored on
  restart.
- If a sealed, verified champion genome exists in data/evolve/champion.json it
  drives the strategy parameters; otherwise the built-in 1.0.0 ensemble runs.
  Hard limits (daily loss, max positions, max size, fee) always come from config.
"""

from __future__ import annotations

import json
import os
import time
from pathlib import Path

from . import __version__ as BOT_VERSION
from . import indicators as ind
from .execution import Execution
from .fear_greed import get as fear_greed_get
from .market import feat, ohlc, ticker_spreads
from .paperbook import MAKER_FEE, TAKER_FEE, PaperBook, paper_fee, qualify_maker_fill
from .risk import entry, should_exit
from .scanner import pairs
from .news_signal import apply_to_score, load_news
from .paper_policy import atr_snapshot, load_params, open_drawdown_blocked, policy_from_env, snapshot_policy
from .signal_filter import from_env as signal_filter_from_env
from .strategies import ensemble, experimental_shadow

URGENT_EXITS = frozenset({
    "catastrophic_stop", "unarmed_stop", "unarmed_time_stop", "time_stop", "portfolio_kill",
    "atr_stop",
})


def _write_json(path: Path, obj: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(obj, indent=1, sort_keys=True))
    os.replace(tmp, path)


def export_settings(evolve_dir: Path, c) -> None:
    """Non-secret numbers the evolution loop needs (hard limits stay authoritative here)."""
    from .evolve.genome import hard_limits_of

    _write_json(evolve_dir / "hard_limits.json", {
        "hard": hard_limits_of(c),
        "strategy": {"min_conf": float(c.min_conf), "sl": float(c.sl), "tp": float(c.tp),
                     "trail": float(c.trail), "cooldown": int(getattr(c, "cooldown", 300))},
        "ts": time.time(),
    })


def load_champion(evolve_dir: Path, c, j):
    from .evolve.seal import SealStore

    try:
        rec, why = SealStore(evolve_dir).load_verified(float(getattr(c, "taker_fee", 0.0026)))
    except Exception as e:  # never let a bad champion stop the paper bot
        rec, why = None, "champion load error: " + type(e).__name__
    if rec:
        j.event("STRATEGY_CHAMPION", id=rec["id"], seal=rec["seal"][:16])
        return rec["genome"], rec["id"]
    j.event("STRATEGY_BUILTIN", reason=why)
    return None, "builtin"


def load_best_so_far(evolve_dir: Path):
    """Read-only evolve best_so_far genome for shadow scoring. Never promotes."""
    path = Path(evolve_dir) / "best_so_far.json"
    try:
        blob = json.loads(path.read_text())
    except Exception:
        return None, None
    genome = blob.get("genome") if isinstance(blob, dict) else None
    if not isinstance(genome, dict) or not genome:
        return None, None
    meta = {k: blob.get(k) for k in ("ts", "incumbent_id", "promoted", "test_fitness", "guard")}
    return genome, meta


def run_paper(api, c, j, once=False):
    from .evolve.genome import apply_genome
    from .evolve import strategy as gstrat

    ex = Execution(api, c, j, execute_orders=False)
    root = Path(j.p).parent
    evolve_dir = root / "evolve"
    fee = float(getattr(c, "taker_fee", TAKER_FEE))
    book = PaperBook(root / "paper_state.json", start_cash=float(os.getenv("PAPER_START_USD", "100000")))
    try:
        export_settings(evolve_dir, c)
    except Exception as e:
        j.event("EXPORT_SETTINGS_ERROR", error=type(e).__name__)
    genome, sid = load_champion(evolve_dir, c, j)
    # Shadow-only: when no sealed champion is driving the book, score with
    # evolve best_so_far. Promotion gates stay untouched (no auto-promote).
    shadow_genome = genome
    if shadow_genome is None:
        shadow_genome, shadow_meta = load_best_so_far(evolve_dir)
        if shadow_genome:
            j.event("SHADOW_BEST_SO_FAR",
                    incumbent=(shadow_meta or {}).get("incumbent_id"),
                    promoted=(shadow_meta or {}).get("promoted"),
                    test_fitness=(shadow_meta or {}).get("test_fitness"))
    # 1.1.0: paper-only entry filters + exit/sizing policy (see signal_filter.py, paper_policy.py).
    sfilter = signal_filter_from_env(root / "signal_filter_state.json")
    policy = policy_from_env(c, root)
    params_path = root / "paper_params.json"
    params_id, params_mtime = "default", None

    def reload_params():
        nonlocal params_id, params_mtime
        pid, fp, pp, mt = load_params(params_path)
        if mt is None or mt == params_mtime:
            return
        params_mtime = mt
        sfilter.p.update(fp)
        if policy is not None:
            policy.p.update(pp)
        params_id = pid
        j.event("PAPER_PARAMS_LOADED", id=pid, signal_filter=fp, policy=pp)

    reload_params()
    peak_equity = book.equity()
    kill_until = 0.0
    cs = apply_genome(c, genome) if genome else c

    def features(rows):
        return gstrat.features(rows, genome) if genome else feat(rows)

    def score(a, b):
        return gstrat.score(a, b, genome) if genome else ensemble(a, b)

    uni = pairs(api)
    legacy = sorted(p for p in book.positions if p not in uni)
    j.event("START", live=c.live, execute_orders=False, mode="paper", strategy=sid,
            version=BOT_VERSION, signal_filter=("on" if sfilter.enabled else "off"),
            paper_policy=("on" if policy is not None else "off"), params=params_id,
            framework=({"atr_stop_mult": policy.p.get("atr_stop_mult"),
                        "atr_target_mult": policy.p.get("atr_target_mult"),
                        "atr_period": policy.p.get("atr_period"),
                        "atr_interval": policy.p.get("atr_interval"),
                        "risk_pct": policy.p.get("risk_pct"),
                        "max_total_exposure": policy.p.get("max_total_exposure"),
                        "max_corr_positions": policy.p.get("max_corr_positions")}
                       if policy is not None else None),
            paper_cash=round(book.cash, 2), paper_equity=round(book.equity(), 2),
            restored_positions=sorted(book.positions),
            universe=uni, universe_n=len(uni))
    if legacy:
        j.event("LEGACY_POSITIONS", pairs=legacy,
                note="still marked and closable in paper; not in the scan universe")
    try:
        _write_json(evolve_dir / "active.json", {"strategy": sid, "pid": os.getpid(), "ts": time.time()})
    except Exception:
        pass
    cooldown_until = {}
    day_key = None
    day_equity = None

    while True:
        try:
            now = time.time()
            for pair, pos in list(book.positions.items()):
                try:
                    features_now = features(ohlc(api, pair, 5))
                    if not features_now:
                        continue
                    price = features_now["price"]
                    book.mark(pair, price)
                    if policy is not None:
                        reason = policy.exit_reason(pair, pos["entry"], price, pos["peak"],
                                                    now - float(pos.get("ts") or now), pos=pos,
                                                    exit_fee=TAKER_FEE)
                        # Re-evaluate non-urgent exits at the maker fee so profit_lock
                        # uses the fee we will actually charge.
                        if reason and reason not in URGENT_EXITS:
                            reason = policy.exit_reason(pair, pos["entry"], price, pos["peak"],
                                                        now - float(pos.get("ts") or now), pos=pos,
                                                        exit_fee=MAKER_FEE) or reason
                    else:
                        reason = should_exit(pos["entry"], price, pos["peak"], cs)
                    if reason:
                        cost = float(pos.get("cost") or 0.0)
                        liq = "taker" if reason in URGENT_EXITS else "maker"
                        fill_px, exit_fee = price, paper_fee(liq)
                        if liq == "maker":
                            ok, mx, _ = qualify_maker_fill("sell", price, price, None)
                            if ok:
                                fill_px = mx
                            else:
                                liq, exit_fee = "taker", TAKER_FEE
                        j.event("EXIT_SIGNAL", pair=pair, reason=reason, price=price,
                                entry=pos["entry"], qty=pos["qty"], liquidity=liq)
                        res = book.sell(pair, fill_px, exit_fee)
                        j.event("PAPER_EXIT", pair=pair, reason=reason, pnl=res["pnl"], fee=res["fee"],
                                cash=round(book.cash, 4), liquidity=liq)
                        cooldown_until[pair] = now + getattr(cs, "cooldown", 300)
                        if res:
                            sfilter.record_exit(pair, res["pnl"], now)
                            if policy is not None and cost > 0:
                                policy.record_exit(pair, res["pnl"] / cost, ts=now)
                except Exception as e:
                    j.event("PAIR_ERROR", pair=pair, error=type(e).__name__)
            book.save()

            reload_params()
            equity = book.equity()
            # 1.1.0 portfolio safety floor: equity drawdown from its peak closes all paper
            # positions and pauses new entries.
            peak_equity = max(peak_equity, equity)
            if policy is not None and book.positions and peak_equity > 0 and \
                    (peak_equity - equity) / peak_equity >= policy.p["portfolio_kill"]:
                j.event("PORTFOLIO_KILL", equity=round(equity, 2), peak=round(peak_equity, 2))
                for kp in list(book.positions):
                    kpos = book.positions[kp]
                    px = float(kpos.get("mark") or kpos["entry"])
                    kres = book.sell(kp, px, fee)
                    if kres:
                        j.event("PAPER_EXIT", pair=kp, reason="portfolio_kill", pnl=kres["pnl"],
                                fee=kres["fee"], cash=round(book.cash, 4))
                        sfilter.record_exit(kp, kres["pnl"], now)
                kill_until = now + policy.p["kill_pause_s"]
                equity = peak_equity = book.equity()
            key = int(now // 86400)
            if day_key != key:
                day_key, day_equity = key, equity
            daily_pnl = (equity - day_equity) / day_equity if day_equity else 0.0

            uni = pairs(api)
            try:
                spreads = ticker_spreads(api, uni)
            except Exception as e:
                j.event("TICKER_ERROR", error=type(e).__name__)
                spreads = {p: None for p in uni}
            fng = fear_greed_get()
            try:
                news = load_news()
            except Exception:
                news = None

            for p in uni:
                try:
                    if p in book.positions or now < cooldown_until.get(p, 0) or now < kill_until:
                        continue
                    rows5, rows15 = ohlc(api, p, 5), ohlc(api, p, 15)
                    a, b = features(rows5), features(rows15)
                    if not a or not b:
                        continue
                    sc, why = score(a, b)
                    shadow = experimental_shadow(a, b, rows=rows5, genome=shadow_genome, fng=fng)
                    # News term (validated, bounded +-0.10): applied after the
                    # ensemble score; inert unless the weekly validation verdict
                    # is fresh and the snapshot is usable. Never blocks the loop.
                    news_adj = 0.0
                    try:
                        sc, news_adj, _ns, why = apply_to_score(sc, why, news, p)
                    except Exception:
                        news_adj = 0.0
                    if sc < cs.min_conf:
                        j.event("OPPORTUNITY_REJECTED", pair=p, score=sc, reasons=why,
                                news_adj=news_adj or None)
                        continue
                    blocked = sfilter.check(p, a, b, ind.compute(rows5), now=now,
                                            score=sc, reasons=why, fng=fng)
                    if blocked:
                        j.event("FILTER_REJECTED", pair=p, score=sc, reason=blocked, reasons=why)
                        continue
                    if open_drawdown_blocked(book.positions, policy):
                        j.event("RISK_REJECTED", pair=p, score=sc, reason="open_drawdown")
                        continue
                    gate = entry(book.cash, a["price"], sc, cs, open_positions=len(book.positions),
                                 daily_pnl=daily_pnl, spread=spreads.get(p))
                    if not gate.ok:
                        j.event("RISK_REJECTED", pair=p, score=sc, reason=gate.reason, shadow=shadow)
                        continue
                    # Fee-aware entry gate (2026-11-30): block a pair whose recent
                    # closed trades lose money net of fees. record_exit stores
                    # net returns after fees, so this is a profitability check,
                    # not just a confidence check.
                    if policy is not None and not policy.expectancy_ok(p, now=now):
                        j.event("EXPECTANCY_REJECTED", pair=p, score=sc, reason="net_expectancy_negative")
                        continue
                    qty = gate.qty
                    atr_value = None
                    if policy is not None:
                        # ATR on the policy interval (15m default) drives both
                        # the 1%-risk sizing and the entry-time stop/target.
                        try:
                            atr_rows = rows15 if int(policy.p.get("atr_interval", 15)) == 15 else ohlc(api, p, int(policy.p.get("atr_interval", 15)))
                            atr_value = ind.atr(atr_rows, int(policy.p.get("atr_period", 14)))
                        except Exception:
                            atr_value = None
                        total_notional = sum(float(v["qty"]) * float(v.get("mark") or v["entry"])
                                             for v in book.positions.values())
                        exposure = sum(float(v["qty"]) * float(v.get("mark") or v["entry"])
                                       for k, v in book.positions.items() if k == p)
                        qty, why_size = policy.size(p, a["price"], book.cash, book.equity(),
                                                    exposure=exposure, score=sc,
                                                    atr_value=atr_value,
                                                    total_exposure=total_notional)
                        if qty <= 0:
                            j.event("RISK_REJECTED", pair=p, score=sc, reason=why_size)
                            continue
                        corr_ok, corr_why = policy.corr_guard_ok(
                            len(book.positions), total_notional, qty * a["price"], book.equity())
                        if not corr_ok:
                            j.event("RISK_REJECTED", pair=p, score=sc, reason=corr_why)
                            continue
                    # Paper-only post-only maker entry (does not touch Execution live path).
                    spread = spreads.get(p)
                    if spread is not None and spread >= 0:
                        limit_px = a["price"] * (1 - float(spread) / 2.0)
                    else:
                        limit_px = a["price"]
                    ok, fill_px, liq = qualify_maker_fill("buy", limit_px, a["price"], spread)
                    if not ok:
                        j.event("PAPER_MAKER_UNFILLED", pair=p, score=sc, limit=limit_px,
                                market=a["price"])
                        continue
                    entry_fee = paper_fee(liq)
                    j.event("SIGNAL", pair=p, score=sc, qty=qty, reasons=why, shadow=shadow,
                            strategy=sid, params=params_id, liquidity=liq,
                            news_adj=news_adj or None,
                            atr_value=atr_value,
                            atr_pct=(atr_value / a["price"]) if atr_value else None)
                    result = ex.buy(p, qty)
                    if result.get("state") == "PAPER_FILLED":
                        snap = atr_snapshot(policy.p, fill_px, atr_value) if policy is not None else None
                        if book.buy(p, qty, fill_px, entry_fee, result.get("cl_ord_id"),
                                    policy=snap, liquidity=liq):
                            j.event("PAPER_POSITION", pair=p, qty=qty, entry=fill_px,
                                    cash=round(book.cash, 4), liquidity=liq, fee=entry_fee,
                                    atr_value=atr_value,
                                    atr_pct=(atr_value / fill_px) if atr_value else None,
                                    atr_stop_px=(snap or {}).get("atr_stop_px"),
                                    atr_target_px=(snap or {}).get("atr_target_px"))
                            cooldown_until[p] = now + getattr(cs, "cooldown", 300)
                        else:
                            j.event("PAPER_REJECTED_CASH", pair=p, qty=qty)
                except Exception as e:
                    j.event("PAIR_ERROR", pair=p, error=type(e).__name__)
            if once:
                return
            time.sleep(c.poll)
        except Exception as e:
            import traceback

            j.event("WORKER_ERROR", error=type(e).__name__, trace=traceback.format_exc())
            if once:
                return
            time.sleep(max(c.poll, 30))
