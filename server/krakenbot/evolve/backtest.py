"""Portfolio walk-forward backtest of a genome on cached OHLC.

Mirrors the paper worker: 5-minute features for entry, 15-minute momentum
for trend confirmation, risk.entry() for sizing and gates (hard limits from
the bot's own config), risk.should_exit() for exits, taker fee on both legs
and per-pair slippage from the public spread feed. Bars are closed bars;
signals fill at the signal bar's close plus slippage (no look-ahead).
"""

from __future__ import annotations

import math
from array import array
from types import SimpleNamespace

from .. import risk
from .genome import apply_genome
from .strategy import min_rows

BARS_PER_YEAR = 365 * 24 * 12  # 5-minute bars


class PairData:
    __slots__ = ("name", "ts", "c", "v", "cn", "ts15", "c15", "bidx", "slip", "_cache", "_pc", "_pc2", "_pv", "_snaps",
                 "h", "l", "h15", "l15", "_atr15", "_atr5")

    def __init__(self, name, rows5, rows15, slip):
        self.name = name
        self.ts = [int(r[0]) for r in rows5]
        self.c = array("d", (float(r[4]) for r in rows5))
        self.v = array("d", (float(r[6]) for r in rows5))
        self.h = array("d", (float(r[2]) for r in rows5))
        self.l = array("d", (float(r[3]) for r in rows5))
        self.h15 = array("d", (float(r[2]) for r in rows15))
        self.l15 = array("d", (float(r[3]) for r in rows15))
        self._atr15 = None
        self._atr5 = None
        base = self.c[0] if self.c and self.c[0] > 0 else 1.0
        self.cn = array("d", (x / base for x in self.c))
        self.ts15 = [int(r[0]) for r in rows15]
        self.c15 = array("d", (float(r[4]) for r in rows15))
        self.slip = float(slip)
        # Last 15-minute bar fully closed when the 5-minute bar i closes.
        self.bidx = array("l", [-1] * len(self.ts))
        j = -1
        n15 = len(self.ts15)
        for i, t in enumerate(self.ts):
            close5 = t + 300
            while j + 1 < n15 and self.ts15[j + 1] + 900 <= close5:
                j += 1
            self.bidx[i] = j
        self._cache = {}
        pc = array("d", [0.0]); pc2 = array("d", [0.0]); pv = array("d", [0.0])
        for x, vv in zip(self.cn, self.v):
            pc.append(pc[-1] + x); pc2.append(pc2[-1] + x * x); pv.append(pv[-1] + vv)
        self._pc, self._pc2, self._pv = pc, pc2, pv
        self._snaps = None

    def snaps(self):
        """Per-bar indicator snapshots (compute_series), cached on the pair."""
        if self._snaps is None:
            from krakenbot.indicators import compute_series
            # Same synthetic OHLC the previous O(n^2) path built (close for o/h/l).
            rows = [[self.ts[i], self.c[i], self.c[i], self.c[i], self.c[i], 0, self.v[i], 0]
                    for i in range(len(self.c))]
            self._snaps = compute_series(rows)
        return self._snaps

    def clear_caches(self):
        self._cache.clear()
        self._snaps = None
        self._atr15 = None
        self._atr5 = None

    def atr_series(self, interval=15, period=14):
        """Wilder ATR mapped onto 5m bars (value of last closed ATR bar).

        interval 15 uses the 15m bars via bidx; interval 5 uses 5m bars.
        Entries are None until the ATR is seeded. True range uses real
        high/low (unlike snaps(), which synthesises from closes).
        """
        cache_attr = "_atr15" if int(interval) == 15 else "_atr5"
        cached = getattr(self, cache_attr)
        if cached is not None and cached[0] == period:
            return cached[1]
        if int(interval) == 15:
            hs, ls, cs = self.h15, self.l15, self.c15
        else:
            hs, ls, cs = self.h, self.l, self.c
        n = len(cs)
        series = [None] * n
        if n >= period + 1:
            trs = []
            for i in range(1, n):
                trs.append(max(hs[i] - ls[i], abs(hs[i] - cs[i - 1]), abs(ls[i] - cs[i - 1])))
            val = sum(trs[:period]) / period
            series[period] = val
            for i in range(period + 1, n):
                val = (val * (period - 1) + trs[i - 1]) / period
                series[i] = val
        if int(interval) == 15:
            out = [series[self.bidx[i]] if self.bidx[i] >= 0 else None for i in range(len(self.c))]
        else:
            out = series
        setattr(self, cache_attr, (period, out))
        return out

    def ret(self):
        k = ("ret",)
        if k not in self._cache:
            c = self.c
            self._cache[k] = array("d", [0.0] + [c[i] / c[i - 1] - 1 if c[i - 1] else 0.0 for i in range(1, len(c))])
        return self._cache[k]

    def mom(self, lb):
        k = ("mom", lb)
        if k not in self._cache:
            c = self.c
            self._cache[k] = array("d", [c[i] / c[i - lb + 1] - 1 if i >= lb - 1 and c[i - lb + 1] else 0.0 for i in range(len(c))])
        return self._cache[k]

    def mom15(self, lb):
        k = ("mom15", lb)
        if k not in self._cache:
            c = self.c15
            self._cache[k] = array("d", [c[i] / c[i - lb + 1] - 1 if i >= lb - 1 and c[i - lb + 1] else 0.0 for i in range(len(c))])
        return self._cache[k]

    def zr(self, w):
        """(z, range) over a w-bar window ending at i (normalised closes)."""
        k = ("zr", w)
        if k not in self._cache:
            cn, pc, pc2 = self.cn, self._pc, self._pc2
            n = len(cn)
            z = array("d", [0.0] * n); rg = array("d", [0.0] * n)
            for i in range(w - 1, n):
                s = pc[i + 1] - pc[i + 1 - w]
                s2 = pc2[i + 1] - pc2[i + 1 - w]
                mean = s / w
                var = s2 / w - mean * mean
                sd = math.sqrt(var) if var > 1e-18 else 1e-12
                z[i] = (cn[i] - mean) / sd
                win = cn[i + 1 - w:i + 1]
                rg[i] = (max(win) - min(win)) / mean if mean else 0.0
            self._cache[k] = (z, rg)
        return self._cache[k]

    def vr(self, w):
        k = ("vr", w)
        if k not in self._cache:
            v, pv = self.v, self._pv
            n = len(v)
            out = array("d", [0.0] * n)
            for i in range(w - 1, n):
                m = (pv[i + 1] - pv[i + 1 - w]) / w
                out[i] = v[i] / (m or 1e-12)
            self._cache[k] = out
        return self._cache[k]


class Dataset:
    def __init__(self, pairs: list):
        self.pairs = [p for p in pairs if len(p.ts) >= 31 and len(p.ts15) >= 31]
        grid = sorted({t for p in self.pairs for t in p.ts})
        self.grid = grid
        pos = {t: k for k, t in enumerate(grid)}
        self.bars_at = [[] for _ in grid]
        for pi, p in enumerate(self.pairs):
            for i, t in enumerate(p.ts):
                self.bars_at[pos[t]].append((pi, i))

    def segments(self, warmup=61, fractions=(0.5, 0.25, 0.25)):
        n = len(self.grid)
        start = min(warmup, n)
        usable = n - start
        a = start + int(usable * fractions[0])
        b = a + int(usable * fractions[1])
        return {"train": (start, a), "val": (a, b), "test": (b, n)}


def simulate(ds: Dataset, g: dict, hard: dict, k0: int, k1: int, policy=None, mins=None) -> dict:
    """Backtest a genome over grid[k0:k1].

    With policy=None (default) this is the legacy genome path: risk.should_exit
    exits and risk.entry sizing, unchanged. With a policy dict (paper_policy
    params) it runs the aggressive framework instead: PaperPolicy ATR
    stop/target exits, 1%-risk ATR sizing, the correlation guard and the
    fee-expectancy entry gate, reusing the live PaperPolicy code so the
    backtest cannot drift from the worker. Sizing runs in USD on a 100k
    book (order/cost minimums are USD) and is normalised back.
    """
    base = SimpleNamespace(
        min_conf=0.62, sl=0.012, tp=0.024, trail=0.01, cooldown=300,
        risk=hard["risk"], max_pos=hard["max_pos"], daily_loss=hard["daily_loss"],
        max_positions=hard["max_positions"], taker_fee=hard["taker_fee"],
    )
    ce = apply_genome(base, g)
    fee = ce.taker_fee
    need = min_rows(g)
    lb, zw, vw = int(g["mom_lb"]), int(g["z_win"]), int(g["vol_win"])
    cd_bars = int(g["cooldown_bars"])
    wt, wb, wv, wm, wmo, wr = (g["w_trend"], g["w_breakout"], g["w_volume"],
                               g["w_meanrev"], g["w_momentum"], g["w_volregime"])
    bmom_t, brng_t, vr_t, zlo, zhi, vrg_t = (g["breakout_mom"], g["breakout_range"], g["vr_min"],
                                             g["z_lo"], g["z_hi"], g["volregime_range"])
    ta_weights = {k: float(g.get(k, 0) or 0) for k in
                  ("w_rsi", "w_macd", "w_ema_cross", "w_atr", "w_bbands", "w_rvol", "w_fng")}
    use_ta = any(ta_weights.values())
    min_conf = ce.min_conf
    P = ds.pairs
    ta_flags = [None] * len(P)
    if use_ta:
        from krakenbot.indicators import flags as ta_flags_fn
        from krakenbot.fear_greed import load_history, value_on
        fng_hist = load_history() if ta_weights.get("w_fng") else {}
        for pi, pd in enumerate(P):
            snaps = pd.snaps()
            fls = [None] * len(pd.c)
            for i in range(need - 1, len(pd.c)):
                fv = value_on(pd.ts[i], fng_hist) if fng_hist else 50
                fls[i] = ta_flags_fn(snaps[i], fv)
            ta_flags[pi] = fls
    policy_obj = None
    ATR = None
    blocked = {}
    START_USD = 100000.0
    if policy is not None:
        from krakenbot.paper_policy import PaperPolicy
        policy_obj = PaperPolicy(ce, params=policy, mins=mins or {},
                                 slippage={p.name: p.slip for p in P})
        _ai = int(policy_obj.p.get("atr_interval", 15))
        _ap = int(policy_obj.p.get("atr_period", 14))
        ATR = [p.atr_series(_ai, _ap) for p in P]
    R = [p.ret() for p in P]
    M = [p.mom(lb) for p in P]
    M15 = [p.mom15(lb) for p in P]
    ZR = [p.zr(zw) for p in P]
    VR = [p.vr(vw) for p in P]

    cash = 1.0
    pos = {}          # pi -> [qty, ref_entry, peak, cost]
    last_px = {}
    cooldown = {}
    equity = []
    day = None
    day_eq = 1.0
    entries = closed = wins = 0
    gross_win = gross_loss = fees = 0.0
    exits = {}
    max_open = 0

    for k in range(k0, k1):
        bars = ds.bars_at[k]
        for pi, i in bars:
            last_px[pi] = P[pi].c[i]
        # Exits first, like the worker.
        if pos:
            for pi, i in bars:
                ps = pos.get(pi)
                if ps is None:
                    continue
                px = P[pi].c[i]
                if px > ps[2]:
                    ps[2] = px
                if policy_obj is not None:
                    reason = policy_obj.exit_reason(
                        P[pi].name, ps[1], px, ps[2], (k - ps[5]) * 300,
                        pos={"policy": ps[4], "entry_fee_rate": fee})
                else:
                    reason = risk.should_exit(ps[1], px, ps[2], ce)
                if reason:
                    gross = ps[0] * px * (1 - P[pi].slip)
                    f = gross * fee
                    proceeds = gross - f
                    fees += f
                    pnl = proceeds - ps[3]
                    cash += proceeds
                    closed += 1
                    if policy_obj is not None and ps[3] > 0:
                        policy_obj.record_exit(P[pi].name, pnl / ps[3], ts=ds.grid[k])
                    exits[reason] = exits.get(reason, 0) + 1
                    if pnl > 0:
                        wins += 1; gross_win += pnl
                    else:
                        gross_loss -= pnl
                    del pos[pi]
                    cooldown[pi] = k + cd_bars
        eq = cash + sum(ps[0] * last_px.get(pi, ps[1]) for pi, ps in pos.items())
        dk = ds.grid[k] // 86400
        if dk != day:
            day, day_eq = dk, eq
        daily_pnl = (eq - day_eq) / day_eq if day_eq else 0.0
        if len(pos) < ce.max_positions and daily_pnl > -abs(ce.daily_loss):
            for pi, i in bars:
                if pi in pos or k < cooldown.get(pi, -1) or i + 1 < need:
                    continue
                p = P[pi]
                bj = p.bidx[i]
                if bj + 1 < need:
                    continue
                r = R[pi][i]; m = M[pi][i]; z, rg = ZR[pi][0][i], ZR[pi][1][i]
                s = 0.0
                if m > 0 and M15[pi][bj] > 0:
                    s += wt
                if m > bmom_t and rg > brng_t:
                    s += wb
                if r > 0:
                    if VR[pi][i] > vr_t:
                        s += wv
                    if zlo < z < zhi:
                        s += wm
                    s += wmo
                if rg > vrg_t:
                    s += wr
                if use_ta and ta_flags[pi] and ta_flags[pi][i]:
                    fl = ta_flags[pi][i]
                    for gene, flag in (("w_rsi", "rsi"), ("w_macd", "macd"),
                                       ("w_ema_cross", "ema_cross"), ("w_atr", "atr"),
                                       ("w_bbands", "bbands"), ("w_rvol", "rvol"),
                                       ("w_fng", "fng")):
                        w = ta_weights[gene]
                        if w and fl.get(flag):
                            s += w
                if s > 1:
                    s = 1.0
                if s < min_conf:
                    continue
                px = p.c[i]
                gate = risk.entry(cash, px, s, ce, open_positions=len(pos), daily_pnl=daily_pnl)
                if not gate.ok:
                    if gate.reason in ("max_positions", "daily_loss_kill_switch"):
                        break
                    continue
                if policy_obj is not None:
                    if not policy_obj.expectancy_ok(p.name, now=ds.grid[k]):
                        blocked["net_expectancy_negative"] = blocked.get("net_expectancy_negative", 0) + 1
                        continue
                    atr_value = ATR[pi][i]
                    if not atr_value:
                        blocked["atr_unavailable"] = blocked.get("atr_unavailable", 0) + 1
                        continue
                    total_notional = sum(q[0] * last_px.get(j, q[1]) for j, q in pos.items()) * START_USD
                    qty_usd, why_size = policy_obj.size(
                        p.name, px, cash * START_USD, eq * START_USD, score=s,
                        atr_value=atr_value, total_exposure=total_notional)
                    if qty_usd <= 0:
                        blocked[why_size] = blocked.get(why_size, 0) + 1
                        continue
                    corr_ok, corr_why = policy_obj.corr_guard_ok(
                        len(pos), total_notional, qty_usd * px, eq * START_USD)
                    if not corr_ok:
                        blocked[corr_why] = blocked.get(corr_why, 0) + 1
                        continue
                    fill = px * (1 + p.slip)
                    budget = qty_usd * fill
                    f = budget * fee
                    cost = (budget + f) / START_USD
                    if cost > cash:
                        continue
                    cash -= cost
                    fees += f / START_USD
                    from krakenbot.paper_policy import atr_snapshot
                    snap = atr_snapshot(policy, fill, atr_value)
                    pos[pi] = [qty_usd / START_USD, px, px, cost, snap, k]
                    entries += 1
                    max_open = max(max_open, len(pos))
                    continue
                budget = gate.qty * px                 # already net of fee reserve
                fill = px * (1 + p.slip)
                qty = budget / fill
                f = budget * fee
                cost = budget + f
                if cost > cash:
                    continue
                cash -= cost
                fees += f
                pos[pi] = [qty, px, px, cost]
                entries += 1
                max_open = max(max_open, len(pos))
            eq = cash + sum(ps[0] * last_px.get(pi, ps[1]) for pi, ps in pos.items())
        equity.append(eq)
    m = metrics(equity, entries, closed, wins, gross_win, gross_loss, fees, exits, len(pos))
    m["max_open"] = max_open
    if policy_obj is not None:
        m["blocked"] = blocked
    return m


def metrics(equity, entries, closed, wins, gross_win, gross_loss, fees, exits, open_n) -> dict:
    n = len(equity)
    if n < 2:
        return {"bars": n, "net": 0.0, "sharpe": 0.0, "sortino": 0.0, "sharpe_seg": 0.0, "sortino_seg": 0.0, "maxdd": 0.0, "entries": 0,
                "closed": 0, "win_rate": 0.0, "profit_factor": 0.0, "fees": 0.0, "exits": {}, "open_end": 0,
                "fitness": IDLE_FITNESS}
    rets = [equity[i] / equity[i - 1] - 1 for i in range(1, n)]
    mean = sum(rets) / len(rets)
    var = sum((r - mean) ** 2 for r in rets) / len(rets)
    sd = math.sqrt(var)
    down = math.sqrt(sum(min(0.0, r) ** 2 for r in rets) / len(rets))
    ann = math.sqrt(BARS_PER_YEAR)
    sharpe = mean / sd * ann if sd > 1e-12 else 0.0
    sortino = mean / down * ann if down > 1e-12 else (10.0 if mean > 0 else 0.0)
    peak = equity[0]
    mdd = 0.0
    for e in equity:
        peak = max(peak, e)
        mdd = max(mdd, (peak - e) / peak if peak else 0.0)
    net = equity[-1] / 1.0 - 1
    seg = math.sqrt(len(rets))
    m = {
        "bars": n, "net": net, "sharpe": sharpe, "sortino": sortino, "maxdd": mdd,
        "sharpe_seg": sharpe / ann * seg, "sortino_seg": sortino / ann * seg if down > 1e-12 else (3.0 if mean > 0 else 0.0),
        "entries": entries, "closed": closed, "win_rate": (wins / closed) if closed else 0.0,
        "profit_factor": (gross_win / gross_loss) if gross_loss > 0 else (float("inf") if gross_win > 0 else 0.0),
        "fees": fees, "exits": exits, "open_end": open_n,
    }
    m["fitness"] = fitness(m)
    return m


IDLE_FITNESS = -3.0
MIN_TRADES = 5          # per scored segment / fold


def fitness(m: dict) -> float:
    """Risk-adjusted score over the segment's own horizon.

    Mean of the segment Sharpe and Sortino (mean/sd * sqrt(bars), i.e. not
    annualised, so short windows do not saturate), minus 20 x max drawdown.
    Plus a profit-factor term and a fee-drag term (2026-11-28 paper study):
    Sharpe alone does not see a 29.5% win rate with tail losses, and fees
    ran 8x the net result over 12 days, so churning must cost fitness.
    Fewer than MIN_TRADES entries shrinks gains and costs 0.5 per missing trade.
    A genome that never trades scores IDLE_FITNESS so the search keeps
    exploring; the promotion gate separately requires a positive OOS return.
    """
    if m["entries"] == 0:
        return IDLE_FITNESS
    clip = lambda x: max(-10.0, min(10.0, x))
    f = 0.5 * clip(m.get("sharpe_seg", 0.0)) + 0.5 * clip(m.get("sortino_seg", 0.0)) - 20.0 * m["maxdd"]
    # Profit factor: reward making money per dollar lost. A strategy can
    # carry a positive Sharpe and still lose money to tail losses.
    pf = m.get("profit_factor")
    if pf is not None and pf == pf:  # skip NaN; a missing key stays neutral
        if pf == float("inf"):
            f += 0.5
        elif pf > 0:
            f += 0.25 * max(-2.0, min(2.0, math.log(pf)))
        else:  # no gross win at all
            f -= 0.5
    # Fee drag: fees are in the same normalised units as the equity curve
    # (start 1.0); capped so the term can never dominate the score.
    f -= 10.0 * min(max(m.get("fees", 0.0), 0.0), 0.2)
    # Few trades = weak evidence: shrink any gain and charge for each missing trade.
    if m["entries"] < MIN_TRADES:
        short = MIN_TRADES - m["entries"]
        if f > 0:
            f *= m["entries"] / MIN_TRADES
        f -= 0.5 * short
    return f


def walk_forward(ds: Dataset, g: dict, hard: dict, k0: int, k1: int, folds: int = 2) -> dict:
    """Score on consecutive folds; fitness is the worst fold (robustness)."""
    size = max(1, (k1 - k0) // folds)
    res = []
    for f in range(folds):
        a = k0 + f * size
        b = k1 if f == folds - 1 else a + size
        res.append(simulate(ds, g, hard, a, b))
    whole = simulate(ds, g, hard, k0, k1)
    whole["fold_fitness"] = [r["fitness"] for r in res]
    whole["wf_fitness"] = min(whole["fold_fitness"])
    return whole
