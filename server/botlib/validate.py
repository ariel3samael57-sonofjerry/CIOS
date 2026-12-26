"""False-positive gate — validation a strategy must pass before an evolve
loop may promote it.

All pooled statistics (net, profit factor, efficiencies, regime and
split-half nets) are computed on per-trade RETURNS — each trade's
``net / entry_price`` (fees included in ``net``) — never on raw price
units.  Price-unit pooling let a single trade on a high-priced asset
(e.g. a $60k pair vs a $0.50 pair) dominate every pooled figure, so
out-of-sample verdicts hinged on which asset a trade happened to land
on rather than on the strategy's edge.  Return pooling is scale-free:
a +1% trade counts the same on every asset.  Thresholds are unchanged
by the basis (net > 0, PF >= 1.0, efficiency floors, Bonferroni).

``validate_strategy`` runs five checks and returns::

    {'pass': bool, 'reasons': [str, ...], 'details': {...}}

``details`` holds the numbers for every check so the evolve logs can show
them.  Every failure appends a human-readable reason string.

The gate is a FILTER, not a stopping condition (Adam's rule, 2026-11-28):
if nothing passes, the evolve loop must keep trying with fresh candidates
(see ``strategies.sample_candidates`` and the ``trials`` record), never
stall, stop, or sit idle.
"""

import math

from .backtest import backtest

__all__ = ["validate_strategy", "t_test_pvalue", "benjamini_hochberg"]


def _norm_sf(x):
    """Survival function of the standard normal, via erf."""
    return 0.5 * math.erfc(x / math.sqrt(2.0))


def t_test_pvalue(returns):
    """Two-sided p-value for a one-sample t-test of mean(return) vs 0,
    using the normal approximation.  Returns 1.0 when there are too few
    returns or zero variance (no evidence either way)."""
    n = len(returns)
    if n < 2:
        return 1.0
    mean = sum(returns) / n
    var = sum((r - mean) ** 2 for r in returns) / (n - 1)
    if var <= 0:
        return 1.0 if mean == 0 else 0.0
    t = mean / math.sqrt(var / n)
    return 2.0 * _norm_sf(abs(t))


def benjamini_hochberg(pvalues):
    """Benjamini-Hochberg adjusted p-values, in the original order."""
    m = len(pvalues)
    if m == 0:
        return []
    order = sorted(range(m), key=lambda i: pvalues[i])
    adj = [0.0] * m
    running = 1.0
    for rank in range(m, 0, -1):
        i = order[rank - 1]
        running = min(running, pvalues[i] * m / rank)
        adj[i] = min(1.0, running)
    return adj


def _slice_ohlc(ohlc, lo, hi):
    return {k: v[lo:hi] for k, v in ohlc.items()}


def _run_all(ohlc_by_asset, strategy_fn, cost, costs_by_asset=None):
    """Backtest the strategy on every asset; return per-asset results and
    pooled trade returns."""
    results = {}
    pooled_returns = []
    for asset, ohlc in ohlc_by_asset.items():
        c = (costs_by_asset or {}).get(asset, cost)
        signals = strategy_fn(ohlc)
        res = backtest(ohlc, signals, cost=c)
        results[asset] = res
        pooled_returns.extend(_returns_of(res))
    return results, pooled_returns


def _trade_return(t):
    """Per-trade net return (fees included): net / entry_price.

    Returns None for a zero entry price (unusable trade)."""
    ep = t.get("entry_price") or 0.0
    if ep == 0:
        return None
    return t["net"] / ep


def _returns_of(res):
    """All usable per-trade returns from one backtest result."""
    out = []
    for t in res["trades"]:
        r = _trade_return(t)
        if r is not None:
            out.append(r)
    return out


def _return_totals(returns):
    """Pooled totals from per-trade returns (scale-free across assets)."""
    gw = sum(r for r in returns if r > 0)
    gl = -sum(r for r in returns if r <= 0)
    pf = (gw / gl) if gl > 0 else (float("inf") if gw > 0 else 0.0)
    return {"n_trades": len(returns), "net": sum(returns),
            "profit_factor": pf, "gross_win": gw, "gross_loss": gl,
            "basis": "per-trade returns (net/entry_price)"}


def _totals(results):
    pooled = []
    for r in results.values():
        pooled.extend(_returns_of(r))
    return _return_totals(pooled)


def _double_cost(cost):
    if not cost:
        return cost
    doubled = dict(cost)
    for key in ("spread_pips", "fee_rate", "slippage", "spread"):
        if key in doubled:
            doubled[key] = float(doubled[key]) * 2.0
    return doubled


def validate_strategy(ohlc_by_asset, strategy_fn, cost,
                      n_candidates_tested=1, min_trades=30,
                      all_pvalues=None, costs_by_asset=None, **thresholds):
    """Validate a strategy across assets.  Thresholds (overridable via
    keyword arguments):

    * ``oos_min_efficiency`` (0.3): OOS net / IS net must be >= this.
    * ``wf_min_efficiency`` (0.4): walk-forward efficiency floor.
    * ``wf_min_profitable_frac`` (0.5): fraction of WF folds profitable.
    * ``alpha`` (0.05): Bonferroni-adjusted p must be < this.
    * ``split_half_max_loss_frac`` (0.5): a half may not lose more than
      this fraction of the full-run net.
    * ``regime_max_loss_mult`` (1.0): one ATR regime may not lose more
      than this multiple of |full net|.
    * ``perturb_tolerance`` (0.5): a +/-10% parameter perturbation must
      keep the net positive and within this fraction of the base net.

    Checks (all must pass):
    1. minimum sample size (total trades >= ``min_trades``);
    2. out-of-sample (70/30 time split): OOS net > 0, OOS profit factor
       >= 1.0, OOS efficiency >= ``oos_min_efficiency``;
    3. walk-forward (4 folds): efficiency >= ``wf_min_efficiency`` and
       at least ``wf_min_profitable_frac`` of folds profitable;
    4. multiple-testing correction: Bonferroni-adjusted p < ``alpha``
       (Benjamini-Hochberg also reported when ``all_pvalues`` is given);
    5. robustness: (a) split-half, (b) ATR volatility regimes, (c)
       parameter perturbation +/-10%, (d) doubled costs.
    """
    oos_min_eff = thresholds.get("oos_min_efficiency", 0.3)
    wf_min_eff = thresholds.get("wf_min_efficiency", 0.4)
    wf_min_frac = thresholds.get("wf_min_profitable_frac", 0.5)
    alpha = thresholds.get("alpha", 0.05)
    half_frac = thresholds.get("split_half_max_loss_frac", 0.5)
    regime_mult = thresholds.get("regime_max_loss_mult", 1.0)
    perturb_tol = thresholds.get("perturb_tolerance", 0.5)

    reasons = []
    details = {}

    # --- full run ------------------------------------------------------
    full, pooled = _run_all(ohlc_by_asset, strategy_fn, cost,
                            costs_by_asset)
    ftot = _totals(full)
    details["full"] = ftot

    # 1. minimum sample size
    if ftot["n_trades"] < min_trades:
        reasons.append(
            f"too few trades: {ftot['n_trades']} < min_trades {min_trades}")
    details["min_trades"] = {"n_trades": ftot["n_trades"],
                             "min_trades": min_trades,
                             "pass": ftot["n_trades"] >= min_trades}

    # 2. out-of-sample --------------------------------------------------
    is_tot = {"n_trades": 0, "net": 0.0, "profit_factor": 0.0,
              "gross_win": 0.0, "gross_loss": 0.0}
    oos_tot = dict(is_tot)
    for asset, ohlc in ohlc_by_asset.items():
        n = len(ohlc["close"])
        split = int(n * 0.7)
        c = (costs_by_asset or {}).get(asset, cost)
        is_res = backtest(_slice_ohlc(ohlc, 0, split),
                          strategy_fn(_slice_ohlc(ohlc, 0, split)), cost=c)
        oos_res = backtest(_slice_ohlc(ohlc, split, n),
                           strategy_fn(_slice_ohlc(ohlc, split, n)), cost=c)
        for tot, res in ((is_tot, is_res), (oos_tot, oos_res)):
            rets = _returns_of(res)
            tot["n_trades"] += len(rets)
            tot["net"] += sum(rets)
            tot["gross_win"] += sum(r for r in rets if r > 0)
            tot["gross_loss"] += sum(-r for r in rets if r <= 0)
    for tot in (is_tot, oos_tot):
        gl = tot["gross_loss"]
        tot["profit_factor"] = (tot["gross_win"] / gl if gl > 0
                                else (float("inf")
                                      if tot["gross_win"] > 0 else 0.0))
    oos_eff = (oos_tot["net"] / is_tot["net"]
               if is_tot["net"] > 0 else None)
    details["out_of_sample"] = {
        "in_sample": is_tot, "out_of_sample": oos_tot,
        "efficiency": oos_eff}
    if oos_tot["net"] <= 0:
        reasons.append(
            f"out-of-sample net <= 0 ({oos_tot['net']:.4g})")
    if oos_tot["profit_factor"] < 1.0:
        reasons.append(
            f"out-of-sample profit factor < 1.0 "
            f"({oos_tot['profit_factor']:.3g})")
    if is_tot["net"] <= 0:
        reasons.append("in-sample net <= 0, OOS efficiency undefined")
    elif oos_eff is not None and oos_eff < oos_min_eff:
        reasons.append(
            f"OOS efficiency {oos_eff:.3f} < {oos_min_eff}")

    # 3. walk-forward ---------------------------------------------------
    n_folds = 4
    fold_nets, fold_is_nets = [], []
    for asset, ohlc in ohlc_by_asset.items():
        n = len(ohlc["close"])
        edges = [round(n * k / (n_folds + 1)) for k in range(n_folds + 2)]
        c = (costs_by_asset or {}).get(asset, cost)
        for k in range(n_folds):
            train = _slice_ohlc(ohlc, 0, edges[k + 1])
            test = _slice_ohlc(ohlc, edges[k + 1], edges[k + 2])
            tr = backtest(train, strategy_fn(train), cost=c)
            te = backtest(test, strategy_fn(test), cost=c)
            if k >= len(fold_nets):
                fold_nets.append(0.0)
                fold_is_nets.append(0.0)
            fold_nets[k] += sum(_returns_of(te))
            fold_is_nets[k] += sum(_returns_of(tr))
    profitable = sum(1 for v in fold_nets if v > 0)
    mean_is = (sum(fold_is_nets) / n_folds) if n_folds else 0.0
    mean_oos = (sum(fold_nets) / n_folds) if n_folds else 0.0
    wf_eff = (mean_oos / mean_is) if mean_is > 0 else None
    details["walk_forward"] = {
        "fold_test_nets": fold_nets, "fold_train_nets": fold_is_nets,
        "efficiency": wf_eff, "profitable_folds": profitable,
        "n_folds": n_folds}
    if mean_is <= 0:
        reasons.append("walk-forward train folds net <= 0, "
                       "efficiency undefined")
    elif wf_eff is not None and wf_eff < wf_min_eff:
        reasons.append(
            f"walk-forward efficiency {wf_eff:.3f} < {wf_min_eff}")
    if profitable / n_folds < wf_min_frac:
        reasons.append(
            f"only {profitable}/{n_folds} walk-forward folds profitable")

    # 4. multiple-testing correction ------------------------------------
    p = t_test_pvalue(pooled)
    p_bonf = min(1.0, p * n_candidates_tested)
    bh = None
    if all_pvalues is not None:
        adj = benjamini_hochberg(list(all_pvalues))
        # BH value for *this* strategy: the p passed in is assumed to be
        # the first entry unless the caller put it elsewhere; report the
        # full adjusted list and the min adjusted value.
        bh = {"adjusted": adj, "min_adjusted": min(adj) if adj else None}
    details["multiple_testing"] = {
        "p_value": p, "n_candidates_tested": n_candidates_tested,
        "bonferroni_p": p_bonf, "benjamini_hochberg": bh,
        "alpha": alpha}
    if p_bonf >= alpha:
        reasons.append(
            f"Bonferroni-adjusted p {p_bonf:.4g} >= alpha {alpha}")

    # 5a. split-half ----------------------------------------------------
    half_nets = []
    for asset, ohlc in ohlc_by_asset.items():
        n = len(ohlc["close"])
        mid = n // 2
        c = (costs_by_asset or {}).get(asset, cost)
        for lo, hi in ((0, mid), (mid, n)):
            sl = _slice_ohlc(ohlc, lo, hi)
            half_nets.append(sum(_returns_of(
                backtest(sl, strategy_fn(sl), cost=c))))
    # aggregate per half across assets: halves were appended asset-major,
    # so regroup: first half of each asset, then second half.
    half1 = sum(half_nets[0::2])
    half2 = sum(half_nets[1::2])
    details["split_half"] = {"half1_net": half1, "half2_net": half2,
                             "full_net": ftot["net"]}
    if ftot["net"] > 0:
        for name, hv in (("first", half1), ("second", half2)):
            if hv < -half_frac * ftot["net"]:
                reasons.append(
                    f"split-half: {name} half net {hv:.4g} < "
                    f"-{half_frac} * full net {ftot['net']:.4g}")

    # 5b. volatility regimes --------------------------------------------
    from .indicators import atr as _atr
    regime_net = {"high": 0.0, "low": 0.0}
    for asset, ohlc in ohlc_by_asset.items():
        res = full[asset]
        if res["n_trades"] == 0:
            continue
        a = _atr(ohlc["high"], ohlc["low"], ohlc["close"], 14)
        defined = sorted(v for v in a if v is not None)
        if not defined:
            continue
        median = defined[len(defined) // 2]
        for t in res["trades"]:
            av = a[t["entry_idx"]]
            if av is None:
                continue
            r = _trade_return(t)
            if r is None:
                continue
            regime_net["high" if av >= median else "low"] += r
    details["volatility_regimes"] = dict(regime_net)
    for name, rv in regime_net.items():
        if rv < -regime_mult * abs(ftot["net"]):
            reasons.append(
                f"volatility regime '{name}' net {rv:.4g} wipes out the "
                f"full-run edge (|full net| {abs(ftot['net']):.4g})")

    # 5c. parameter perturbation ----------------------------------------
    params = getattr(strategy_fn, "params", None)
    factory = getattr(strategy_fn, "factory", None)
    perturb = {}
    if factory and params and factory != "composite":
        from .strategies import REGISTRY
        base_net = ftot["net"]
        for key, val in params.items():
            if not isinstance(val, (int, float)) or isinstance(val, bool):
                continue
            for sign, label in ((1, "plus10"), (-1, "minus10")):
                new_val = val * (1 + sign * 0.10)
                if isinstance(val, int):
                    new_val = max(1, int(round(new_val)))
                    if new_val == val:
                        new_val = val + sign
                new_params = dict(params)
                new_params[key] = new_val
                try:
                    fn = REGISTRY[factory](**new_params)
                    res, _ = _run_all(ohlc_by_asset, fn, cost,
                                      costs_by_asset)
                    pnet = _totals(res)["net"]
                except Exception as exc:  # noqa: BLE001 - record, don't crash
                    pnet = None
                    perturb[f"{key}_{label}"] = {"net": None,
                                                 "error": str(exc)}
                    reasons.append(
                        f"parameter perturbation {key} {label}: "
                        f"re-run failed ({exc})")
                    continue
                perturb[f"{key}_{label}"] = {"net": pnet}
                if pnet is None or pnet <= 0:
                    reasons.append(
                        f"parameter perturbation {key} {label}: net "
                        f"{pnet} <= 0 (knife-edge)")
                elif base_net > 0 and abs(pnet - base_net) / base_net \
                        > perturb_tol:
                    reasons.append(
                        f"parameter perturbation {key} {label}: net "
                        f"{pnet:.4g} differs from base {base_net:.4g} by "
                        f"more than {perturb_tol:.0%}")
    else:
        perturb = {"skipped": "strategy exposes no numeric parameters "
                              "(composite or untagged callable)"}
    details["parameter_perturbation"] = perturb

    # 5d. doubled costs --------------------------------------------------
    dcost = _double_cost(cost)
    dcosts = None
    if costs_by_asset:
        dcosts = {a: _double_cost(c) for a, c in costs_by_asset.items()}
    dres, _ = _run_all(ohlc_by_asset, strategy_fn, dcost, dcosts)
    dnet = _totals(dres)["net"]
    details["doubled_costs"] = {"net": dnet, "base_net": ftot["net"]}
    if dnet <= 0:
        reasons.append(
            f"doubled costs: net {dnet:.4g} <= 0 (edge is cost-fragile)")

    return {"pass": not reasons, "reasons": reasons, "details": details}
