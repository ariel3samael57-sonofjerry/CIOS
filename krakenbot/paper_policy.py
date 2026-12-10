DEFAULTS = {
    "trail": 0.006,
    "atr_stop_mult": 0.0,
}

def paper_trailing_stop(price, atr):
    return price * (1 - DEFAULTS["trail"])

"""Paper exit + sizing policy added in 1.1.0 (PAPER ONLY; the live worker never imports this).

Ariel's 1.1.0 rules for paper trading:
  * Normal exits only at a net profit after round-trip taker fees + slippage.
  * No tight stop-outs: a losing position is held (patience), with a wide
    catastrophic stop per position, a max-hold time stop and a portfolio
    drawdown kill as the safety floor.
  * Trailing stop arms only once the position is in profit above fees.
  * Fee-aware sizing: risk-per-trade cap (config risk, measured against the
    catastrophic stop), max exposure per coin (config max_pos), Kraken
    ordermin / costmin / lot_decimals respected.
  * More size to pairs with positive recent net expectancy, less to losers
    (bounded 0.5x..1.5x and never above the per-coin cap).

Hard limits (daily loss, max positions, max position fraction, risk, fee)
still come from config; this module only decides paper exits and paper
quantities inside those limits. It never places orders.
"""

from __future__ import annotations

import json
import math
import os
import time
from pathlib import Path

DEFAULTS = {
    "slippage": 0.0005,          # per leg; overridden per pair by evolve meta.json
    "min_net_profit": 0.002,     # profit exits must clear fees+slippage by this much
    "arm_buffer": 0.002,         # trail arms once net gain >= min_net + arm_buffer
    "trail": 0.004,              # trail distance from peak once armed
    "catastrophic_stop": 0.10,   # per-position safety floor (net)
    "max_hold_s": 96 * 3600,     # time stop: close after this even at a loss
    "portfolio_kill": 0.05,      # close all + pause if equity falls 5% from its peak
    "kill_pause_s": 24 * 3600,
    "winner_lookback": 5,
    "expectancy_min_exits": 3,
    "expectancy_cooldown_s": 0,  # >0: a fee-gate-blocked pair may probe again after this pause  # entries blocked only after this many closed trades on the pair
    "winner_gain": 40.0,         # size mult = 1 + gain * mean recent net return
    "mult_min": 0.5,
    "mult_max": 1.5,
    "unarmed_stop": 0.04,        # tighter net stop for new positions that never arm
    "unarmed_max_hold_s": 24 * 3600,
    # Aggressive framework (2026-12-01, Kraken parity with forex #875-#878).
    # ATR exits stay OFF (mult 0) until a validated parameter set is promoted
    # via paper_params.json; sizing/guard params are inert while ATR is off
    # except the correlation caps, which only bind above their defaults.
    "atr_period": 14,            # ATR lookback (bars of atr_interval)
    "atr_interval": 15,          # candle interval (minutes) the ATR is read from
    "atr_stop_mult": 0.0,        # stop = entry - mult * ATR (long); 0 disables
    "atr_target_mult": 0.0,      # target = entry + mult * ATR (long); 0 disables
    "risk_pct": 0.01,            # equity fraction risked to the ATR stop per trade
    "max_total_exposure": 0.60,  # correlation guard: aggregate open notional cap (frac of equity)
    "max_corr_positions": 3,     # correlation guard: max concurrent same-direction positions
    "min_notional_frac": 0.0,    # dust-reject: min final notional as frac of equity (0 = off; stock arm 0.01)
}
POLICY_SNAP_KEYS = (
    "catastrophic_stop", "trail", "min_net_profit", "arm_buffer",
    "unarmed_stop", "unarmed_max_hold_s", "max_hold_s",
    "atr_period", "atr_interval", "atr_stop_mult", "atr_target_mult", "risk_pct",
)
OPEN_DRAWDOWN_BLOCK = 0.03

# Kraken public AssetPairs minimums (2026-11-23). Refreshed by
# `python -m krakenbot.paper_policy refresh-mins` (public endpoint, no keys).
MINS_PATH_DEFAULT = "data/asset_minimums.json"


def net_return(entry, px, fee, slip, exit_fee=None):
    """Net return of a long round trip after fees and slippage on both legs.

    `fee` is the entry-leg rate. `exit_fee` defaults to the same rate (backward
    compatible with the original taker-taker formula).
    """
    if entry <= 0:
        return 0.0
    xf = fee if exit_fee is None else exit_fee
    return px * (1 - xf - slip) / (entry * (1 + fee + slip)) - 1


def snapshot_policy(params):
    """Entry-time stop/trail/min_net snapshot stored on a new paper position."""
    p = dict(DEFAULTS)
    p.update(params or {})
    return {k: float(p[k]) for k in POLICY_SNAP_KEYS}


def atr_levels(entry, atr_value, stop_mult, target_mult):
    """(stop_px, target_px) for a long from entry-time ATR; Nones when disabled.

    Levels are fixed at entry (never trailed or tightened), mirroring the
    forex #875 exits. A non-positive ATR or multiplier disables that leg.
    """
    try:
        entry = float(entry)
        atr_value = float(atr_value)
    except (TypeError, ValueError):
        return None, None
    if entry <= 0 or atr_value <= 0:
        return None, None
    stop = entry - float(stop_mult) * atr_value if float(stop_mult or 0) > 0 else None
    target = entry + float(target_mult) * atr_value if float(target_mult or 0) > 0 else None
    if stop is not None and stop <= 0:
        stop = None
    return stop, target


def atr_snapshot(params, entry, atr_value):
    """Policy snapshot for a new position, with ATR levels merged in."""
    snap = snapshot_policy(params)
    p = dict(DEFAULTS)
    p.update(params or {})
    stop, target = atr_levels(entry, atr_value, p["atr_stop_mult"], p["atr_target_mult"])
    if stop is not None:
        snap["atr_stop_px"] = stop
    if target is not None:
        snap["atr_target_px"] = target
    try:
        av = float(atr_value)
    except (TypeError, ValueError):
        av = 0.0
    if av > 0:
        snap["atr_value"] = av
        snap["atr_pct"] = av / float(entry) if float(entry or 0) > 0 else None
    return snap


def effective_params(current, pos=None):
    """Params for an open position: never tighten stop/trail/min_net vs entry.

    Legacy positions (no snapshot) also keep the wider of current vs the
    factory defaults (10% catastrophic stop, etc.).
    """
    cur = dict(DEFAULTS)
    cur.update(current or {})
    snap = (pos or {}).get("policy") if pos else None
    legacy = not bool(snap)
    src = dict(snap) if snap else {}

    def _wider_stop(key):
        vals = [float(cur[key])]
        if key in src:
            vals.append(float(src[key]))
        if legacy:
            vals.append(float(DEFAULTS[key]))
        return max(vals)

    def _looser_threshold(key):
        # Raising min_net / arm_buffer tightens profit_lock and arming.
        vals = [float(cur[key])]
        if key in src:
            vals.append(float(src[key]))
        if legacy:
            vals.append(float(DEFAULTS[key]))
        return min(vals)

    out = dict(cur)
    out["catastrophic_stop"] = _wider_stop("catastrophic_stop")
    out["trail"] = _wider_stop("trail")
    out["unarmed_stop"] = _wider_stop("unarmed_stop")
    out["unarmed_max_hold_s"] = _wider_stop("unarmed_max_hold_s")
    out["max_hold_s"] = _wider_stop("max_hold_s")
    out["min_net_profit"] = _looser_threshold("min_net_profit")
    out["arm_buffer"] = _looser_threshold("arm_buffer")
    return out, legacy


def open_drawdown_blocked(positions, policy, threshold=None):
    """True if any open position is at or below `-threshold` net (default 3%)."""
    floor = -abs(float(OPEN_DRAWDOWN_BLOCK if threshold is None else threshold))
    if not positions:
        return False
    fee = float(getattr(policy, "fee", 0.0026)) if policy is not None else 0.0026
    slip_fn = policy.slip if policy is not None else (lambda pair: 0.0005)
    for pair, pos in positions.items():
        entry = float(pos.get("entry") or 0.0)
        mark = float(pos.get("mark") or entry)
        if entry <= 0:
            continue
        rate = pos.get("entry_fee_rate")
        ef = float(rate) if rate is not None else fee
        if net_return(entry, mark, ef, slip_fn(pair)) <= floor:
            return True
    return False


class PaperPolicy:
    def __init__(self, c, params=None, mins=None, slippage=None):
        self.c = c
        self.p = dict(DEFAULTS)
        self.p.update(params or {})
        self.fee = float(getattr(c, "taker_fee", 0.0026))
        self.mins = dict(mins or {})
        self.slip_map = dict(slippage or {})
        self.pair_rets = {}
        self.pair_last_exit = {}

    # ---- exits -------------------------------------------------------------
    def slip(self, pair):
        return float(self.slip_map.get(pair, self.p["slippage"]))

    def round_trip_cost(self, pair):
        return 2 * self.fee + 2 * self.slip(pair)

    def take_profit_level(self, pair):
        """Gross gain needed for a take-profit: never below fees+slippage+min_net."""
        return max(float(getattr(self.c, "tp", 0.024)),
                   self.round_trip_cost(pair) + self.p["min_net_profit"] + 0.001)

    def exit_reason(self, pair, entry, px, peak, held_s, pos=None, exit_fee=None):
        p, legacy = effective_params(self.p, pos)
        s = self.slip(pair)
        rate = (pos or {}).get("entry_fee_rate")
        entry_fee = float(rate) if rate is not None else self.fee
        xf = self.fee if exit_fee is None else float(exit_fee)
        net = net_return(entry, px, entry_fee, s, exit_fee=xf)
        peak_net = net_return(entry, peak, entry_fee, s, exit_fee=xf)
        if net <= -p["catastrophic_stop"]:
            return "catastrophic_stop"
        # Aggressive framework: entry-time ATR levels (long-only book).
        # atr_stop is the primary loss exit (volatility-scaled, tighter than
        # the catastrophic floor); atr_target is the designed profit exit.
        snap = (pos or {}).get("policy") or {}
        atr_stop_px = snap.get("atr_stop_px")
        atr_target_px = snap.get("atr_target_px")
        if atr_stop_px is not None and px <= float(atr_stop_px):
            return "atr_stop"
        if atr_target_px is not None and px >= float(atr_target_px):
            return "atr_target"
        armed = peak_net >= p["min_net_profit"] + p["arm_buffer"]
        # Armed (and legacy) winners trail past the old 2.4% take-profit cap.
        if armed:
            if px <= peak * (1 - p["trail"]) and net >= p["min_net_profit"]:
                return "trail_profit"
            # profit_lock may only close at a strictly positive net after fees.
            if net > 0 and net <= p["min_net_profit"]:
                return "profit_lock"
        elif not legacy:
            if atr_stop_px is None and net <= -p["unarmed_stop"]:
                return "unarmed_stop"
            if p["unarmed_max_hold_s"] and held_s >= p["unarmed_max_hold_s"]:
                return "unarmed_time_stop"
        if p["max_hold_s"] and held_s >= p["max_hold_s"]:
            return "time_stop"
        return None

    # ---- learning: which pairs are paying -----------------------------------
    def record_exit(self, pair, net_ret, ts=None):
        r = self.pair_rets.setdefault(pair, [])
        r.append(float(net_ret))
        del r[:-int(self.p["winner_lookback"])]
        if ts is not None:
            self.pair_last_exit[pair] = float(ts)

    def pair_multiplier(self, pair):
        r = self.pair_rets.get(pair) or []
        if not r:
            return 1.0
        m = 1.0 + self.p["winner_gain"] * (sum(r) / len(r))
        return max(self.p["mult_min"], min(self.p["mult_max"], m))

    def expectancy_ok(self, pair, now=None):
        """Fee-aware entry gate: block a pair whose recent trades lose money net of fees.

        Returns True when entry is allowed. A pair is blocked only once it has
        at least `expectancy_min_exits` closed trades recorded (via record_exit,
        which stores net returns after fees) and their mean net return is
        negative. Pairs with too few exits, or with a non-negative mean net
        return, are allowed. This is the entry-side counterpart to
        pair_multiplier, which only shrinks size on losing pairs instead of
        stopping them.

        Recovery (2026-12-01): a blocked pair records no new exits, so with
        the legacy behaviour it could never un-block within the policy's
        lifetime. With `expectancy_cooldown_s` > 0, a blocked pair whose
        last exit is at least that old gets a fresh probe: its stale returns
        are cleared and entry is allowed (the gate re-arms on new exits).
        Default 0 keeps the legacy permanent block.
        """
        r = self.pair_rets.get(pair) or []
        if len(r) < int(self.p.get("expectancy_min_exits", 3)):
            return True
        if (sum(r) / len(r)) >= 0.0:
            return True
        cooldown = float(self.p.get("expectancy_cooldown_s") or 0)
        if cooldown > 0 and now is not None:
            last = self.pair_last_exit.get(pair)
            if last is not None and float(now) - float(last) >= cooldown:
                self.pair_rets[pair] = []
                return True
        return False

    # ---- correlation guard ---------------------------------------------------
    def corr_guard_ok(self, open_count, total_notional, new_notional, equity):
        """(ok, reason): cap same-direction (all-long spot) concentration.

        Every Kraken USD spot alt is BTC-beta, so the guard treats the whole
        book as one correlated cluster: at most `max_corr_positions`
        concurrent positions and at most `max_total_exposure` of equity in
        aggregate open notional. Mirrors forex #876's same-direction cap.
        """
        if int(open_count) >= int(self.p["max_corr_positions"]):
            return False, "corr_max_positions"
        if equity > 0 and float(total_notional) + float(new_notional) > equity * float(self.p["max_total_exposure"]):
            return False, "corr_total_exposure"
        return True, "ok"

    def corr_matrix_ok(self, candidate_pair, open_pairs, closes_by_pair,
                       corr_max=1.0, corr_win=60):
        """(ok, reason): correlation-matrix filter; see module corr_matrix_ok.

        Evolve-candidate dimension (corr_max/corr_win genes, job #2481):
        defaults reproduce the incumbent (filter disabled). This only
        ever adds a block on top of corr_guard_ok; it never loosens the
        existing caps.
        """
        return corr_matrix_ok(candidate_pair, open_pairs, closes_by_pair,
                              corr_max, corr_win)

    # ---- perception: closed-trade pattern stats ------------------------------
    def perception_stats(self):
        """Win rate / expectancy / profit factor from recorded net returns.

        In-memory view (pair_rets); krakenbot.perception rebuilds the same
        stats durably from the journal for evolve/research consumption.
        """
        def _stats(rets):
            n = len(rets)
            if not n:
                return {"trades": 0, "win_rate": 0.0, "expectancy": 0.0, "profit_factor": 0.0}
            wins = [r for r in rets if r > 0]
            losses = [r for r in rets if r <= 0]
            gl = -sum(losses)
            pf = (sum(wins) / gl) if gl > 0 else (float("inf") if wins else 0.0)
            return {"trades": n, "win_rate": len(wins) / n,
                    "expectancy": sum(rets) / n, "profit_factor": pf}
        per_pair = {pair: _stats(r) for pair, r in self.pair_rets.items() if r}
        all_rets = [r for rets in self.pair_rets.values() for r in rets]
        return {"global": _stats(all_rets), "per_pair": per_pair}

    # ---- sizing --------------------------------------------------------------
    def size(self, pair, price, cash, equity, exposure=0.0, score=1.0,
             atr_value=None, total_exposure=0.0):
        """Return (qty, reason). qty 0 means do not enter.

        Aggressive framework (ATR on): notional risks `risk_pct` of equity
        to the ATR stop (notional = risk_usd / stop_frac), scaled by the
        pair's expectancy multiplier but never above the 1%-risk notional,
        then capped by the per-coin cap (config max_pos), the correlation
        guard's aggregate exposure cap, and available cash. A stop inside
        round-trip costs is rejected (the trade cannot pay for itself).

        Legacy path (ATR off): base notional is equity * risk * confidence,
        scaled 0.5x..1.5x by recent net expectancy, capped so a
        catastrophic-stop loss never exceeds `risk` of equity.
        """
        c = self.c
        if price <= 0 or cash <= 0 or equity <= 0:
            return 0.0, "no_cash_or_price"
        coin_cap = max(0.0, equity * float(c.max_pos) - exposure)
        cost_factor = 1 + self.fee + self.slip(pair)
        agg_cap = max(0.0, equity * float(self.p["max_total_exposure"]) - float(total_exposure or 0.0))
        atr_mult = float(self.p.get("atr_stop_mult") or 0.0)
        try:
            atr_v = float(atr_value) if atr_value is not None else 0.0
        except (TypeError, ValueError):
            atr_v = 0.0
        if atr_mult > 0 and atr_v > 0:
            stop_frac = atr_mult * atr_v / price
            if stop_frac <= self.round_trip_cost(pair):
                return 0.0, "atr_stop_inside_costs"
            risk_usd = equity * float(self.p.get("risk_pct") or c.risk)
            risk_notional = risk_usd / stop_frac
            notional = min(risk_notional * self.pair_multiplier(pair), risk_notional)
            notional = min(notional, coin_cap, agg_cap, cash / cost_factor)
        else:
            base = equity * float(c.risk) * min(1.0, max(0.25, float(score)))
            risk_cap = equity * float(c.risk) / max(self.p["catastrophic_stop"], 1e-6)
            notional = min(base * self.pair_multiplier(pair), risk_cap)
            notional = min(notional, coin_cap, agg_cap, cash / cost_factor)
        # Dust-reject (Adam-approved 2026-12-05, xStocks sizing backtest
        # rule D): after all caps, a final notional below min_notional_frac
        # of equity is declined instead of traded (cap-remainder dust).
        min_notional = equity * float(self.p.get("min_notional_frac") or 0.0)
        if min_notional > 0 and notional < min_notional:
            return 0.0, "below_min_notional"
        m = self.mins.get(pair) or {}
        dec = int(m.get("lot_decimals", 8))
        qty = math.floor(notional / price * 10 ** dec) / 10 ** dec
        ordermin = float(m.get("ordermin", 0.0) or 0.0)
        costmin = float(m.get("costmin", 0.0) or 0.0)
        if qty < ordermin or qty * price < costmin:
            need = max(ordermin, costmin / price)
            # The exchange-minimum bump may not create a sub-threshold
            # position or exceed the aggregate cap.
            if need * price <= min(coin_cap, agg_cap, cash / cost_factor) \
                    and need * price >= min_notional:
                qty = math.ceil(need * 10 ** dec) / 10 ** dec
            elif min_notional > 0 and need * price < min_notional:
                return 0.0, "below_min_notional"
            else:
                return 0.0, "below_min_order"
        if qty <= 0:
            return 0.0, "qty_zero"
        if min_notional > 0 and qty * price < min_notional:
            return 0.0, "below_min_notional"
        return qty, "ok"


def _aligned_log_returns(cand_closes, held_closes, corr_win):
    """Log-return series for two tail-aligned close series, or None.

    Alignment is by position from the most recent bar backwards (both
    series are bar-aligned by the caller). Uses up to the last
    `corr_win` closes; fewer than 4 aligned closes (3 returns) is
    insufficient data. Bars with a non-positive or unparseable close on
    either side are dropped pairwise so the two return series stay
    aligned with each other.
    """
    def _seq(v):
        if isinstance(v, dict):
            v = v.get("closes") or []
        try:
            return list(v)
        except TypeError:
            return []
    a, b = _seq(cand_closes), _seq(held_closes)
    n = min(len(a), len(b))
    if n < 4:
        return None
    try:
        win = int(corr_win)
    except (TypeError, ValueError):
        win = 60
    if win < 4:
        win = 4
    a, b = a[-win:], b[-win:]
    ra, rb = [], []
    for i in range(1, len(a)):
        try:
            a0, a1 = float(a[i - 1]), float(a[i])
            b0, b1 = float(b[i - 1]), float(b[i])
        except (TypeError, ValueError):
            continue
        if a0 <= 0 or a1 <= 0 or b0 <= 0 or b1 <= 0:
            continue
        ra.append(math.log(a1 / a0))
        rb.append(math.log(b1 / b0))
    if len(ra) < 3:
        return None
    return ra, rb


def _pearson(xs, ys):
    """Pearson correlation, or None on zero variance."""
    n = len(xs)
    mx = sum(xs) / n
    my = sum(ys) / n
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    sxx = sum((x - mx) ** 2 for x in xs)
    syy = sum((y - my) ** 2 for y in ys)
    if sxx <= 0 or syy <= 0:
        return None
    r = sxy / math.sqrt(sxx * syy)
    return max(-1.0, min(1.0, r))


def corr_matrix_ok(candidate_pair, open_pairs, closes_by_pair, corr_max, corr_win):
    """(ok, reason): correlation-matrix entry filter (paper/evolve only).

    Pearson correlation of log returns over the last `corr_win` aligned
    bars between the candidate pair and each held pair. Entry is blocked
    ("corr_matrix") when the largest |corr| exceeds `corr_max`.
    Insufficient data or zero variance fails open to the incumbent
    ("corr_matrix_insufficient"); `corr_max` >= 1.0 disables the filter
    ("corr_matrix_disabled", the incumbent genome default). The
    candidate itself is excluded from the held comparison (adding to an
    existing position is the corr_guard_ok caps' concern, and those caps
    are unchanged and never loosened by this filter).
    """
    try:
        cmax = float(corr_max)
    except (TypeError, ValueError):
        return True, "corr_matrix_insufficient"
    if cmax >= 1.0:
        return True, "corr_matrix_disabled"
    held = [p for p in (open_pairs or []) if p != candidate_pair]
    if not held:
        return True, "ok"
    closes = closes_by_pair or {}
    cand = closes.get(candidate_pair)
    if cand is None:
        return True, "corr_matrix_insufficient"
    worst = None
    for pair in held:
        pair_closes = closes.get(pair)
        if pair_closes is None:
            continue
        rets = _aligned_log_returns(cand, pair_closes, corr_win)
        if rets is None:
            continue
        r = _pearson(rets[0], rets[1])
        if r is None:
            continue
        worst = abs(r) if worst is None else max(worst, abs(r))
    if worst is None:
        return True, "corr_matrix_insufficient"
    if worst > cmax:
        return False, "corr_matrix"
    return True, "ok"


def load_mins(path=None):
    path = Path(path or os.environ.get("KRAKENBOT_MINS_PATH", MINS_PATH_DEFAULT))
    try:
        return json.loads(path.read_text())
    except Exception:
        return {}


def load_slippage(path=None):
    path = Path(path or os.environ.get("CIOS_EVOLVE_META", str(Path.home() / "cios/data/meta.json")))
    try:
        return dict(json.loads(path.read_text()).get("slippage") or {})
    except Exception:
        return {}


def refresh_mins(api, path=None):
    """Public AssetPairs only (no keys). Writes {pair: ordermin, costmin, lot_decimals}."""
    d = api.public("AssetPairs") or {}
    out = {}
    for name, v in d.items():
        if not isinstance(v, dict):
            continue
        try:
            out[name] = {"ordermin": float(v.get("ordermin") or 0),
                         "costmin": float(v.get("costmin") or 0),
                         "lot_decimals": int(v.get("lot_decimals") or 8)}
        except (TypeError, ValueError):
            continue
    path = Path(path or MINS_PATH_DEFAULT)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(out, indent=1, sort_keys=True))
    os.replace(tmp, path)
    return out


def load_params(path):
    """Promoted paper params written by the research job: (id, filter_params, policy_params, mtime)."""
    path = Path(path)
    try:
        mt = path.stat().st_mtime
        j = json.loads(path.read_text())
    except Exception:
        return "default", {}, {}, None
    return (str(j.get("id") or "promoted"), dict(j.get("signal_filter") or {}),
            dict(j.get("policy") or {}), mt)


def policy_from_env(c, data_root):
    """Paper worker factory. KRAKENBOT_PAPER_POLICY=off keeps the 1.0.0 exits/sizing."""
    off = os.environ.get("KRAKENBOT_PAPER_POLICY", "on").strip().lower() in ("0", "off", "false", "no")
    if off:
        return None
    root = Path(data_root)
    return PaperPolicy(c, mins=load_mins(root / "asset_minimums.json"), slippage=load_slippage())
