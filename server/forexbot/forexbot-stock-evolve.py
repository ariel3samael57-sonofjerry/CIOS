"""Forex-arm stock evolution (PAPER ONLY).

Validates stock strategy candidates through the same gate as the FX
arm: botlib.validate_strategy (5-check false-positive gate: min trades,
OOS, walk-forward, Bonferroni, robustness incl. doubled costs) plus the
explicit +/-10% parameter perturbation the FX evolve runs alongside it.
Promotion writes state/stock-strategy.json for stock_loop.py. Nothing
promotes without passing the gate (keep-trying: incumbent retained).

Cadence: invoked at the 7 daily forex evolve slots (+2m); no-ops unless
a new completed daily bar exists since the last evaluation.

Costs: per-asset botlib cost dicts from the live liquidity snapshot —
fee_rate = xStock taker 0.08% (charged once per trade on close, the
botlib convention) and slippage = half-spread in price units.
"""

import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, "/root/cios/stocks")
sys.path.insert(0, "/root/cios")
from paper_guard import PaperGuard
import strategy as strat
import xstocks as xs

from botlib import validate as _val
from botlib import strategies as _strats
from botlib.backtest import backtest as _bt_backtest

BASE = os.path.dirname(os.path.abspath(__file__))
STATE = os.path.join(BASE, "state")
STOCK_CFG_PATH = os.path.join(STATE, "stock-strategy.json")
EVOLVE_STATE = os.path.join(STATE, "stock-evolve-state.json")
EVOLVE_LOG = os.path.join(STATE, "stock-evolve-log.jsonl")
TAKER_FEE = 0.0008

_NON_PROMOTABLE = ("news_sentiment", "flow_momentum", "flow_leader")

EMA_GRID = [(8, 21), (12, 26), (20, 50), (10, 30), (5, 20), (15, 40)]


def now_iso():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def load_cfg():
    cfg = {"strategy_family": "ema_cross",
           "strategy_params": {"fast": 20, "slow": 50},
           "strategy_components": []}
    try:
        with open(STOCK_CFG_PATH) as f:
            cfg.update(json.load(f))
    except Exception:
        pass
    return cfg


def build_fn(family, params):
    def build(fam, prm):
        if fam == "ema_cross":
            fast = int(prm.get("fast", 20))
            slow = int(prm.get("slow", 50))

            def fn(ohlc, _f=fast, _s=slow):
                closes = ohlc.get("close") or []
                ef = strat.ema(closes, _f)
                es = strat.ema(closes, _s)
                return [1 if a > b else (-1 if a < b else 0)
                        for a, b in zip(ef, es)]
            fn.params = dict(prm)
            return fn
        fn = _strats.make_strategy(fam, **prm)
        fn.params = dict(prm)
        return fn
    return build


def validate_with_perturb(ohlc_by_asset, family, params, costs_by_asset,
                          n_candidates):
    """botlib gate + explicit +/-10% perturbation (FX evolve parity)."""
    build = build_fn(family, params)
    fn = build(family, params)
    fn.params = {}
    res = _val.validate_strategy(ohlc_by_asset, fn, cost=None,
                                 costs_by_asset=costs_by_asset,
                                 n_candidates_tested=n_candidates)
    base_net = (res.get("details") or {}).get("full", {}).get("net")
    reasons = list(res.get("reasons") or [])
    perturb = {}
    for key, val in (params or {}).items():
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
                pfn = build(family, new_params)
                pnet = 0.0
                for pair, ohlc in ohlc_by_asset.items():
                    pnet += _bt_backtest(ohlc, pfn(ohlc),
                                         cost=costs_by_asset[pair])["total_pnl"]
            except Exception as exc:
                perturb["%s_%s" % (key, label)] = {"net": None, "error": str(exc)}
                reasons.append("parameter perturbation %s %s: re-run failed (%s)"
                               % (key, label, exc))
                continue
            perturb["%s_%s" % (key, label)] = {"net": pnet}
            if pnet is None or pnet <= 0:
                reasons.append("parameter perturbation %s %s: net %s <= 0 "
                               "(knife-edge)" % (key, label, pnet))
            elif base_net and base_net > 0 and abs(pnet - base_net) / base_net > 0.5:
                reasons.append("parameter perturbation %s %s: net %.4g differs "
                               "from base %.4g by more than 50%%"
                               % (key, label, pnet, base_net))
    res.setdefault("details", {})["parameter_perturbation"] = perturb
    res["reasons"] = reasons
    res["pass"] = not reasons
    return res


def candidates():
    specs = []
    for fast, slow in EMA_GRID:
        specs.append({"family": "ema_cross",
                      "params": {"fast": fast, "slow": slow}})
    for fam in sorted(_strats.REGISTRY):
        if fam in _NON_PROMOTABLE or fam == "ema_cross":
            continue
        try:
            _strats.make_strategy(fam)
        except Exception:
            continue
        specs.append({"family": fam, "params": {}})
    return specs


def promote(spec):
    cfg = load_cfg()
    cfg["strategy_family"] = spec["family"]
    cfg["strategy_params"] = spec.get("params") or {}
    cfg["strategy_components"] = []
    if spec["family"] == "ema_cross":
        cfg["fast_ema"] = spec["params"].get("fast", 20)
        cfg["slow_ema"] = spec["params"].get("slow", 50)
        cfg["name"] = "EMA%s/%s crossover, H4 (stocks)" % (cfg["fast_ema"],
                                                           cfg["slow_ema"])
    else:
        cfg["name"] = "%s, H4 (stocks)" % spec["family"]
    tmp = STOCK_CFG_PATH + ".tmp"
    with open(tmp, "w") as f:
        json.dump(cfg, f, indent=1)
    os.replace(tmp, STOCK_CFG_PATH)
    return cfg


def main():
    PaperGuard().check()
    force = "--force" in sys.argv
    universe = xs.load_universe()
    wl = xs.load_watchlist()
    snap = xs.load_liquidity()
    eligible = xs.eligible_pairs(universe, wl, snap)
    if not eligible:
        print("stock-evolve: no eligible pairs")
        return 0
    client = xs.PublicClient()
    ohlc_by_asset = {}
    costs = {}
    daily_ts = 0
    for pair in eligible:
        try:
            rows = xs.fetch_bars(client, pair, 240)
            rows_d = xs.fetch_bars(client, pair, 1440)
        except Exception as e:
            print("stock-evolve: skip %s (%s)" % (pair, type(e).__name__))
            continue
        if len(rows) < 200:
            continue
        d = xs.bars_to_ohlc_dict(rows)
        ohlc_by_asset[pair] = d
        sp = (snap.get(pair) or {}).get("spread") or 0.001
        last = d["close"][-1]
        costs[pair] = {"fee_rate": TAKER_FEE,
                       "slippage": xs.median_spread_slippage(sp) * last}
        if rows_d:
            daily_ts = max(daily_ts, int(rows_d[-1][0]))
    if not ohlc_by_asset:
        print("stock-evolve: insufficient history")
        return 0

    state = {}
    try:
        with open(EVOLVE_STATE) as f:
            state = json.load(f)
    except Exception:
        pass
    if not force and state.get("last_daily_ts") == daily_ts:
        print("stock-evolve: no new completed daily bar; no-op")
        return 0

    cfg = load_cfg()
    specs = candidates()
    n_cand = len(specs) + 1
    inc_spec = {"family": cfg.get("strategy_family") or "ema_cross",
                "params": cfg.get("strategy_params") or {}}
    inc_res = validate_with_perturb(ohlc_by_asset, inc_spec["family"],
                                    inc_spec["params"], costs, n_cand)
    inc_net = (inc_res.get("details") or {}).get("full", {}).get("net") or 0.0
    print("stock-evolve: incumbent %s pass=%s net=%.4f"
          % (inc_spec["family"], inc_res.get("pass"), inc_net))

    best, best_res, best_net = None, None, None
    results = []
    for spec in specs:
        if spec["family"] == inc_spec["family"] and \
                spec["params"] == inc_spec["params"]:
            continue
        try:
            res = validate_with_perturb(ohlc_by_asset, spec["family"],
                                        spec["params"], costs, n_cand)
        except Exception as e:
            print("stock-evolve: candidate %s error %s"
                  % (spec["family"], type(e).__name__))
            continue
        net = (res.get("details") or {}).get("full", {}).get("net") or 0.0
        results.append({"spec": spec, "pass": bool(res.get("pass")),
                        "net": net, "reasons": res.get("reasons") or []})
        print("stock-evolve: %-28s pass=%s net=%.4f"
              % (spec["family"], res.get("pass"), net))
        if res.get("pass") and (best is None or net > best_net):
            best, best_res, best_net = spec, res, net

    promoted = False
    reason = "no_candidate_passed_gate"
    if best is not None:
        if not inc_res.get("pass") or best_net > inc_net:
            promote(best)
            promoted = True
            reason = "gate_passed_and_beats_incumbent"
        else:
            reason = "gate_passed_but_not_better_than_incumbent"

    rec = {"ts": now_iso(), "daily_ts": daily_ts,
           "incumbent": {"spec": inc_spec, "pass": bool(inc_res.get("pass")),
                         "net": inc_net},
           "best": ({"spec": best, "net": best_net} if best else None),
           "promoted": promoted, "reason": reason,
           "candidates": results}
    with open(EVOLVE_LOG, "a") as f:
        f.write(json.dumps(rec) + "\n")
    with open(EVOLVE_STATE, "w") as f:
        json.dump({"last_daily_ts": daily_ts, "ts": now_iso(),
                   "promoted": promoted}, f, indent=1)
    print("stock-evolve: promoted=%s (%s)" % (promoted, reason))
    return 0


if __name__ == "__main__":
    sys.exit(main())
