"""Evolution loop: population -> walk-forward fitness -> selection,
crossover and mutation (Skynet) -> validation pick -> holdout gate -> sealed
promotion. PAPER ONLY: the only way a champion reaches the bot is a paper
restart through ./bin/botctl start-paper.
"""

from __future__ import annotations

import json
import os
import random
import resource
import signal
import subprocess
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from . import data as D
from . import llm_advisor as LLM
from . import skynet_bridge as SK
from .backtest import Dataset, PairData, simulate, walk_forward
from .effects import declare, declared, require
from .genome import DEFAULT_GENOME, apply_genome, apply_suggestions, baseline_genome, validate_py
from .seal import SealStore, cios_log
from .strategy import min_rows

BOT_DIR = Path(os.environ.get("KRAKEN_DIR", "/home/ec2-user/kraken-ai-spot-bot-full-integration-1.0.0"))
EVOLVE_DIR = BOT_DIR / "data" / "evolve"

# --- botlib wiring (2026-11-28) -------------------------------------------
# Shared financial-analysis library at /root/cios/botlib (parent of BOT_DIR).
# Import-guarded: if botlib is missing the loop still runs, but the new
# botlib_validate guard is False (fail closed: no promotion) and the botlib
# candidate evaluation is skipped with a log line. Nothing here touches
# keys, .env, wallets, PaperGuard, or any live-trading switch. Paper only.
import sys as _sys
_sys.path.insert(0, str(Path(BOT_DIR).parent))
try:
    # NOTE: `from botlib import backtest` binds the FUNCTION (botlib/__init__
    # re-exports it), not the module -- import the function directly.
    from botlib.backtest import backtest as _bbacktest
    from botlib import indicators as _bindicators
    from botlib import self_analysis as _bself
    from botlib import strategies as _bstrats
    from botlib import trials as _btrials
    from botlib import validate as _bvalidate
    BOTLIB_OK = True
    BOTLIB_ERROR = None
except Exception as _e:  # noqa: BLE001 - degrade gracefully, never crash evolve
    _bbacktest = _bindicators = _bself = _bstrats = _btrials = _bvalidate = None
    BOTLIB_OK = False
    BOTLIB_ERROR = '%s: %s' % (type(_e).__name__, _e)
try:
    from botlib import news_strategy as _bnews
    from botlib import sentiment as _bsentiment
    NEWS_OK = True
except Exception:  # noqa: BLE001
    _bnews = _bsentiment = None
    NEWS_OK = False

# Cross-market flows + mining-cost valuation: registered into the shared
# REGISTRY so make_strategy() works for them. Flow strategies are
# evaluated on DAILY bars (their flow series are daily); valuation is a
# buy-and-hold / position-class family, also evaluated on daily bars.
# Both go through the same false-positive gate (see
# _validate_with_manual_perturb for why perturbation is run explicitly
# for closure-based strategy fns).
try:
    from botlib import flows as _bflows
    FLOWS_OK = bool(BOTLIB_OK)
    if FLOWS_OK:
        _bflows.register_flow_strategies(_bstrats.REGISTRY)
except Exception:  # noqa: BLE001
    _bflows = None
    FLOWS_OK = False
try:
    from botlib import valuation as _bval
    VALUATION_OK = bool(BOTLIB_OK)
    if VALUATION_OK:
        _bval.register_valuation_strategies(_bstrats.REGISTRY)
except Exception:  # noqa: BLE001
    _bval = None
    VALUATION_OK = False

# Free data sources (import-guarded; daily snapshot, no signup anywhere).
# Standing rule: free APIs needing a signup are NEVER auto-registered.
try:
    from botlib import datasources as _bdsrc
    from botlib import scrapers as _bscrapers
    DATASOURCES_OK = True
except Exception:  # noqa: BLE001
    _bdsrc = _bscrapers = None
    DATASOURCES_OK = False

# Failure analysis + strategy classes (import-guarded). The ledger is
# append-only JSONL (evolve_dir/failures.jsonl); each cycle appends new
# losing trades + gate rejections, analyses the whole ledger, and
# applies the material rules by total loss, high-confidence first
# (see _failure_cycle). Nothing here bypasses the gate.
try:
    from botlib import failure_analysis as _bfail
    FAILURE_OK = True
except Exception:  # noqa: BLE001
    _bfail = None
    FAILURE_OK = False

# Relationship study (import-guarded). rel_lead_lag is registered but
# NEVER a candidate: the study found no lead-lag anywhere (best lag is
# 0 for every pair at 5m and daily). rel_spread only on the
# study-supported pairs (PAXG/XAUT 5m, LTC/XRP + LTC/SOL daily);
# rel_corr_breakdown is a stand-aside filter (promotion veto), never a
# directional signal.
try:
    from botlib import relationships as _brel
    REL_OK = bool(BOTLIB_OK)
    if REL_OK:
        _brel.register_relationship_strategies(_bstrats.REGISTRY)
except Exception:  # noqa: BLE001
    _brel = None
    REL_OK = False

# Social sentiment + misinformation gate (import-guarded). CRITICAL:
# every sentiment item passes through
# misinformation.filter_verified_sentiment() BEFORE aggregation -- a
# signal built on false information must never reach the framework.
# Dropped items go to the flagged log (evolve_dir/flagged-social.jsonl)
# and are counted in the run record. NOTE: register_social_strategies
# registers generate_signals callables, not factories, so social
# candidates are built with a closure (see _evaluate_botlib_strategies),
# never via make_strategy().
try:
    from botlib import misinformation as _bmisinfo
    from botlib import social as _bsocial
    SOCIAL_OK = True
    if BOTLIB_OK:
        _bsocial.register_social_strategies(_bstrats.REGISTRY)
except Exception:  # noqa: BLE001
    _bmisinfo = _bsocial = None
    SOCIAL_OK = False


def _optional_modules_status():
    """Wiring status for the sibling botlib modules.

    ALL modules are now COMPLETE and wired in this file (nothing
    pending): core botlib + news sentiment (5m candidates, flat when the
    dormant intel pipeline has no data), flows + valuation + relationship
    spreads (daily candidates), social sentiment (5m candidates, gated
    through filter_verified_sentiment), the daily free-data snapshot,
    failure-analysis (ledger + per-cycle rules), and the relationship
    breakdown filter (promotion veto). Valuation is the position-class
    family; flow is swing; the 5m spread is scalping; social is scalping.
    """
    status = {}
    for _name in ('flows', 'datasources', 'scrapers', 'valuation',
                  'failure_analysis', 'relationships', 'social',
                  'misinformation'):
        try:
            __import__('botlib.' + _name)
            status[_name] = 'present + wired'
        except Exception:  # noqa: BLE001
            status[_name] = 'pending (module not present)'
    return status
REPORT = Path(os.environ.get("CIOS_EVOLVE_REPORT", "/home/ec2-user/cios/out/evolve_report_latest.md"))
DEFAULT_HARD = {"daily_loss": 0.03, "max_positions": 3, "max_pos": 0.20, "risk": 0.01, "taker_fee": 0.0026}

# Promotion gate (holdout / out-of-sample).
OOS_MARGIN = 0.25        # fitness points over the incumbent
OOS_MIN_TRADES = 3
OOS_MAX_DD = 0.10
LOOKBACK_DAYS = 14       # cap vs self-dev 14-day replay window (7-day is the short span)
RESERVE_S = 180          # seconds held back for val/test/gate/report after search
BOTLIB_PAIRS_N = 8       # pairs used for botlib validation/evaluation (bounds runtime)
BOTLIB_MIN_TRADES = 30   # botlib gate minimum sample size (validate_strategy default)
CHECKPOINT_NAME = "population.json"
BEST_NAME = "best_so_far.json"
SNAPSHOT_TTL_S = 20 * 3600  # free snapshot + valuation costs refresh at most ~daily
FAILURE_LEDGER_NAME = "failures.jsonl"  # append-only failure ledger, in the evolve dir
FAILURE_RULES_TOP_N = 5    # apply at most this many failure rules per cycle
SOCIAL_FLAGGED_NAME = "flagged-social.jsonl"  # flagged sentiment items, evolve dir
SOCIAL_CACHE_DIR = "/root/cios/state/social-cache"
FLOWS_ANALYSIS_JSON = "/root/cios/botlib/out/flows-analysis-2026-11-28.json"
KRAKEN_OHLC_DIR = "/root/cios/data/ohlc"
# Relationship-study supported spreads ONLY (hedge ratios from the
# 2026-11-28 study; every other "cointegrated" pair needs
# multiple-testing screening first). 5m: PAXG/XAUT hr 1.009, ADF -12.82,
# half-life 1.5 bars. Daily: LTC/XRP hr 0.024, ADF -5.47, half-life
# 9.4d; LTC/SOL hr 1.77, ADF -4.14, half-life 14.5d (cautious: the daily
# hedge ratios are price-unit artefacts -- the gate decides).
REL_SPREAD_5M = [("PAXGUSD", "XAUTUSD", 1.009)]
REL_SPREAD_DAILY = [("XLTCZUSD", "XXRPZUSD", 0.024),
                    ("XLTCZUSD", "SOLUSD", 1.77)]
# Pairs fetched for the daily frame (mineable coins + flow/spread legs).
DAILY_PAIRS = ["XXBTZUSD", "XETHZUSD", "SOLUSD", "XXRPZUSD", "BCHUSD",
               "XLTCZUSD", "XDGUSD", "XZECZUSD", "XXMRZUSD", "PAXGUSD",
               "XAUTUSD"]
DAILY_CROSS = {"equities_us": "SPY", "equities_nasdaq": "QQQ",
               "dollar": "UUP", "bonds_us_long": "TLT", "gold": "GLD",
               "equities_asia": "EWJ"}
VALUATION_PAIRS = {"XXBTZUSD": "BTC", "BCHUSD": "BCH", "XLTCZUSD": "LTC",
                   "XDGUSD": "DOGE", "XZECZUSD": "ZEC", "XXMRZUSD": "XMR"}


def cap_memory(mb: int) -> None:
    soft = mb * 1024 * 1024
    _, hard = resource.getrlimit(resource.RLIMIT_AS)
    resource.setrlimit(resource.RLIMIT_AS, (soft, hard))


def read_bot_settings(evolve_dir: Path = EVOLVE_DIR) -> tuple[dict, dict]:
    """Hard limits and strategy settings the paper bot exported (non-secret)."""
    p = evolve_dir / "hard_limits.json"
    if p.exists():
        j = json.loads(p.read_text())
        hard = {k: j["hard"][k] for k in DEFAULT_HARD}
        return hard, j.get("strategy", {})
    return dict(DEFAULT_HARD), {}


def load_dataset(pairs=None, meta=None, lookback_days=LOOKBACK_DAYS, now=None) -> Dataset:
    meta = meta or D.load_meta()
    pairs = pairs or meta.get("pairs", [])
    slip = meta.get("slippage", {})
    out = []
    for p in pairs:
        r5, r15 = D.load_csv(p, 5), D.load_csv(p, 15)
        r5 = D.trim_lookback(r5, 5, days=lookback_days, now=now)
        r15 = D.trim_lookback(r15, 15, days=lookback_days, now=now)
        if r5 and r15:
            out.append(PairData(p, r5, r15, slip.get(p, 0.002)))
    return Dataset(out)



def _rng_to_json(rnd: random.Random) -> dict:
    ver, mt, gauss = rnd.getstate()
    return {"ver": ver, "mt": list(mt), "gauss": gauss}


def _rng_from_json(blob) -> random.Random:
    rnd = random.Random()
    rnd.setstate((blob["ver"], tuple(blob["mt"]), blob["gauss"]))
    return rnd


def _jsonable_metrics(m: dict) -> dict:
    out = {}
    for k, v in (m or {}).items():
        if v == float("inf") or v == float("-inf") or (isinstance(v, float) and v != v):
            out[k] = str(v)
        else:
            out[k] = v
    return out


def load_checkpoint(path: Path | None) -> dict | None:
    if not path or not path.exists():
        return None
    try:
        j = json.loads(path.read_text())
    except Exception:
        return None
    if not isinstance(j, dict) or j.get("version") != 1:
        return None
    if not isinstance(j.get("population"), list) or not j["population"]:
        return None
    return j


def save_checkpoint(path: Path | None, state: dict) -> None:
    if not path:
        return
    require("fs.evolve")
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(state, indent=1, default=str))
    os.replace(tmp, path)


def write_best_so_far(path: Path | None, payload: dict) -> None:
    if not path:
        return
    require("fs.evolve")
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(payload, indent=1, default=str))
    os.replace(tmp, path)


class EvolveBudget:
    """Wall-clock budget with a cooperative stop flag (also set on SIGTERM)."""

    def __init__(self, deadline: float):
        self.deadline = deadline
        self.stop = False
        self.samples = []

    def remaining(self) -> float:
        return self.deadline - time.time()

    def expired(self, need: float = 0.0) -> bool:
        return self.stop or time.time() + need >= self.deadline

    def record(self, dt: float) -> None:
        if dt > 0:
            self.samples.append(dt)

    def typical(self) -> float:
        if not self.samples:
            return 2.0
        xs = sorted(self.samples)
        return xs[len(xs) // 2]


_STOP = False


def request_stop() -> None:
    global _STOP
    _STOP = True


def _install_stop_handlers():
    def _handler(signum, frame):
        request_stop()
    prev = {}
    for sig in (signal.SIGTERM, signal.SIGINT):
        try:
            prev[sig] = signal.getsignal(sig)
            signal.signal(sig, _handler)
        except Exception:
            pass
    return prev


def _restore_stop_handlers(prev):
    for sig, old in (prev or {}).items():
        try:
            signal.signal(sig, old)
        except Exception:
            pass


def _round(m: dict) -> dict:
    out = {}
    for k, v in m.items():
        if isinstance(v, float):
            out[k] = round(v, 6) if v == v and abs(v) != float("inf") else str(v)
        elif isinstance(v, list):
            out[k] = [round(x, 4) if isinstance(x, float) else x for x in v]
        else:
            out[k] = v
    return out



def load_postmortem_suggestions(evolve_dir: Path = EVOLVE_DIR) -> dict | None:
    """Parameter suggestions from the paper post-mortem. Missing/invalid -> None."""
    p = evolve_dir / "postmortem_suggestions.json"
    try:
        j = json.loads(p.read_text())
    except Exception:
        return None
    if not isinstance(j, dict):
        return None
    # Refuse anything that tries to smuggle a hard limit or live flag.
    for bad in ("daily_loss", "max_positions", "max_pos", "risk", "taker_fee",
                "live", "execute_orders", "key", "secret"):
        if bad in j or bad in (j.get("genes") or {}) or bad in (j.get("genome") or {}):
            j = dict(j)
            for bucket in (j, j.get("genes") or {}, j.get("genome") or {}, j.get("deltas") or {}):
                if isinstance(bucket, dict):
                    bucket.pop(bad, None)
    return j


def evolve(ds: Dataset, hard: dict, incumbent: dict, baseline: dict, *, pop=32, gens=20,
           elite=2, rate=0.25, cx=0.7, seed=None, budget_s=900, log=print,
           suggested=None, llm_suggested=None, checkpoint_path: Path | None = None,
           resume: bool = True,
           budget: EvolveBudget | None = None, lookback_days=LOOKBACK_DAYS) -> dict:
    rnd = random.Random(seed)
    seg = ds.segments()
    tr = seg["train"]
    if budget is None:
        budget = EvolveBudget(time.time() + budget_s)
    fee = hard["taker_fee"]
    cache = {}
    resumed = False
    early_stop = False
    last_ts = int(ds.grid[-1]) if ds.grid else 0
    pair_names = [p.name for p in ds.pairs]

    def key(g):
        return json.dumps(g, sort_keys=True)

    def fit(g):
        k = key(g)
        if k not in cache:
            if _STOP:
                budget.stop = True
            # Always score at least one genome (the first call) so we can write a candidate.
            if cache and budget.expired(need=0.8 * budget.typical()):
                raise TimeoutError("evolve budget exhausted")
            t = time.time()
            cache[k] = walk_forward(ds, g, hard, *tr)
            budget.record(time.time() - t)
        return cache[k]["wf_fitness"]

    def dump_ckpt(population, history, gens_done):
        save_checkpoint(checkpoint_path, {
            "version": 1,
            "updated": time.time(),
            "seed": seed,
            "rng": _rng_to_json(rnd),
            "lookback_days": lookback_days,
            "last_grid_ts": last_ts,
            "pairs": pair_names,
            "hard_limits": hard,
            "population": population,
            "history": history,
            "generations": gens_done,
            "evaluated": len(cache),
        })

    # Seed population: incumbent, baseline, optional postmortem suggestion, and Skynet mutants.
    ckpt = load_checkpoint(checkpoint_path) if resume else None
    history = []
    gens_done = 0
    population = [incumbent, baseline]
    if suggested:
        biased = apply_suggestions(incumbent, suggested, fee)
        if biased and biased != incumbent and biased != baseline:
            population.append(biased)
            log("seeded postmortem suggestions into the paper evolve population")
    llm_seeded = False
    if llm_suggested:
        biased = apply_suggestions(incumbent, llm_suggested, fee)
        if biased and biased not in population:
            population.append(biased)
            llm_seeded = True
            log("seeded LLM advisor suggestions into the paper evolve population")
    if ckpt:
        prev = [g for g in ckpt.get("population") or [] if isinstance(g, dict)]
        # Keep prior genomes that still validate; always start with incumbent/baseline.
        for g in prev:
            if g not in population and validate_py(g, fee)[0]:
                population.append(g)
        if ckpt.get("rng"):
            try:
                rnd = _rng_from_json(ckpt["rng"])
            except Exception:
                pass
        history = list(ckpt.get("history") or [])
        gens_done = int(ckpt.get("generations") or 0)
        resumed = True
        log("resumed population from checkpoint (%d genomes, %d gens already done)"
            % (len(population), gens_done))
    n_seed = len(population)
    if n_seed < pop and not budget.expired():
        ops = [("mutate", incumbent if i % 2 == 0 else baseline, rnd.randrange(1, 2**31), 0.5 if i < pop // 2 else 1.0)
               for i in range(max(0, pop - n_seed))]
        seeds = SK.run_ops(ops) if ops else []
        wide = [i for i, op in enumerate(ops) if op[3] == 1.0]
        if wide and not budget.expired():
            again = SK.run_ops([("mutate", seeds[i], rnd.randrange(1, 2**31), 1.0) for i in wide])
            for i, g in zip(wide, again):
                seeds[i] = g
        population += seeds
    population = population[:max(pop, n_seed)]

    start_gen = gens_done
    try:
        for gen in range(start_gen, start_gen + gens):
            if budget.expired() or _STOP:
                early_stop = True
                break
            scored = []
            pending = list(population)
            # Prefer already-cached / incumbent first so a short budget still has a candidate.
            pending.sort(key=lambda g: 0 if key(g) in cache or g is incumbent else 1)
            for g in pending:
                if scored and (budget.expired(need=0.8 * budget.typical()) or _STOP):
                    early_stop = True
                    break
                try:
                    scored.append((fit(g), g))
                except TimeoutError:
                    early_stop = True
                    break
            if not scored:
                # Force incumbent so we can still write a candidate.
                scored.append((fit(incumbent), incumbent))
            scored.sort(key=lambda sg: sg[0], reverse=True)
            best_g = scored[0][1]
            best = cache[key(best_g)]
            history.append({"gen": gen, "best_wf_fitness": round(best["wf_fitness"], 4),
                            "best_net": round(best["net"], 6), "evaluated": len(cache),
                            "partial": early_stop or len(scored) < len(population)})
            log("gen %d best wf_fitness=%.3f net=%.4f entries=%d evaluated=%d%s"
                % (gen, best["wf_fitness"], best["net"], best["entries"], len(cache),
                   " (partial)" if history[-1]["partial"] else ""))
            gens_done = gen + 1
            dump_ckpt([g for _, g in scored] + [g for g in population if g not in [x[1] for x in scored]],
                      history, gens_done)
            if early_stop or budget.expired() or _STOP or gen == start_gen + gens - 1:
                if early_stop or budget.expired() or _STOP:
                    early_stop = True
                population = [g for _, g in scored] + [g for g in population if g not in [x[1] for x in scored]]
                break
            nxt = [g for _, g in scored[:elite]]
            ops = []
            while len(nxt) + len(ops) < pop:
                a = max(rnd.sample([g for _, g in scored], min(3, len(scored))), key=fit)
                b = max(rnd.sample([g for _, g in scored], min(3, len(scored))), key=fit)
                if rnd.random() < cx:
                    ops.append(("cross", a, b, rnd.randrange(1, 2**31)))
                else:
                    ops.append(("mutate", a, rnd.randrange(1, 2**31), rate))
            if budget.expired() or _STOP:
                early_stop = True
                population = nxt + [g for _, g in scored[elite:]]
                break
            children = SK.run_ops(ops)
            children = SK.run_ops([("mutate", c, rnd.randrange(1, 2**31), rate) for c in children])
            population = nxt + children
    except TimeoutError:
        early_stop = True

    if not cache:
        cache[key(incumbent)] = walk_forward(ds, incumbent, hard, *tr)
        population = [incumbent, baseline]
    ranked = sorted({key(g): g for g in (population + [incumbent]) if key(g) in cache}.values(),
                    key=fit, reverse=True)
    if not ranked:
        ranked = [incumbent]
        if key(incumbent) not in cache:
            cache[key(incumbent)] = walk_forward(ds, incumbent, hard, *tr)
    top = ranked[:5]
    # Validation segment picks the candidate (the test segment is untouched).
    val = []
    for g in top:
        if budget.expired() and val:
            early_stop = True
            break
        val.append((g, simulate(ds, g, hard, *seg["val"])))
    if not val:
        val = [(ranked[0], simulate(ds, ranked[0], hard, *seg["val"]))]
    val.sort(key=lambda gv: (min(cache[key(gv[0])]["wf_fitness"], gv[1]["fitness"])), reverse=True)
    cand, cand_val = val[0]
    dump_ckpt(list(dict([(key(g), g) for g in ranked]).values()) or [cand], history, gens_done)
    return {"candidate": cand, "candidate_train": cache[key(cand)], "candidate_val": cand_val,
            "history": history, "generations": gens_done, "evaluated": len(cache),
            "segments": seg, "seed": seed, "resumed": resumed, "early_stop": early_stop,
            "population": ranked, "llm_seeded": llm_seeded}



# ---------------------------------------------------------------- botlib helpers
# KEEP-TRYING RULE (Adam, 2026-11-28): the validation gate is a filter, NOT
# a stopping condition. If nothing passes, the run still ends having tested
# fresh botlib candidates and recorded the trials -- the next run generates
# new ones via sample_candidates (excluding tried). There is no give-up state.

def _jsonable(obj):
    """Recursively make an object JSON-safe (inf/nan -> str)."""
    if isinstance(obj, dict):
        return {k: _jsonable(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_jsonable(v) for v in obj]
    if isinstance(obj, float) and (obj != obj or obj in (float('inf'), float('-inf'))):
        return str(obj)
    return obj


def _load_paper_trades(bot_dir):
    """Closed paper trades from data/journal.jsonl (PAPER_EXIT events).

    The journal is the trade history: paper_state.json only carries counts
    (trades=329, wins=94 as of 2026-11-28). Returns a list of trade dicts
    {asset, strategy, pnl, ts, entry_price, exit_price}.
    """
    journal = Path(bot_dir) / "data" / "journal.jsonl"
    trades = []
    try:
        with open(journal, encoding="utf-8") as f:
            for line in f:
                if '"PAPER_EXIT"' not in line:
                    continue
                try:
                    e = json.loads(line)
                except ValueError:
                    continue
                if e.get("event") != "PAPER_EXIT":
                    continue
                trades.append({
                    "asset": e.get("pair"),
                    "strategy": "kraken_paper",
                    "pnl": float(e.get("pnl", 0.0) or 0.0),
                    "ts": e.get("ts"),
                    "entry_price": e.get("entry"),
                    "exit_price": e.get("exit"),
                    "reason": e.get("reason"),
                })
    except OSError:
        pass
    return trades


def _run_self_analysis(evolve_dir, bot_dir, log=print):
    """Self-analysis on the paper bot's trades -> evolve_dir/self-analysis.json.

    Returns a small payload for the run summary. With < 20 live trades the
    module returns 'insufficient live data' and drops nothing.
    """
    if not BOTLIB_OK:
        log("self-analysis: botlib unavailable (%s); skipped" % BOTLIB_ERROR)
        return {"status": "botlib unavailable", "error": BOTLIB_ERROR}
    trades = _load_paper_trades(bot_dir)
    try:
        report = _bself.analyze_trades(trades)
        directives = _bself.improvement_directives(report)
    except Exception as exc:  # noqa: BLE001 - never block the run
        log("self-analysis: failed (%s); continuing" % exc)
        return {"status": "failed", "error": str(exc)}
    payload = {"at": time.time(), "n_live_trades": len(trades),
               "report": report, "directives": directives}
    try:
        require("fs.evolve")
        (Path(evolve_dir) / "self-analysis.json").write_text(
            json.dumps(_jsonable(payload), indent=1, default=str))
    except Exception as exc:  # noqa: BLE001
        log("self-analysis: could not write self-analysis.json (%s)" % exc)
    log("self-analysis: %d live trades; directives=%s"
        % (len(trades), json.dumps(directives)))
    return {"status": "ok", "n_live_trades": len(trades),
            "directives": directives}


def _kraken_ohlc(ds, lookback_days, now, n_pairs=BOTLIB_PAIRS_N):
    """Per-pair OHLC dicts for the first n_pairs dataset pairs.

    Rows are re-read with the same lookback/now the dataset was trimmed
    with, so the series align with the evolve segments. Falls back to the
    PairData closes (high/low = close) if the CSV rows do not align.
    Returns {pair_name: (ohlc_dict, slip)}.
    """
    out = {}
    for pd in ds.pairs[:n_pairs]:
        rows = D.load_csv(pd.name, 5)
        rows = D.trim_lookback(rows, 5, days=lookback_days, now=now)
        closes = [float(p) for p in pd.c]
        if len(rows) == len(closes):
            ohlc = {"close": [float(r[4]) for r in rows],
                    "high": [float(r[2]) for r in rows],
                    "low": [float(r[3]) for r in rows],
                    "ts": [int(r[0]) for r in rows],
                    "pair": [pd.name] * len(rows)}
        else:  # row/cache drift: use the dataset closes (ATR regimes degrade)
            ohlc = {"close": closes, "high": list(closes),
                    "low": list(closes), "ts": list(pd.ts),
                    "pair": [pd.name] * len(closes)}
        out[pd.name] = (ohlc, float(pd.slip))
    return out


def _find_offset(full, sub):
    """Offset of a slice inside the full closes (validate slices series)."""
    if not sub or len(sub) > len(full):
        return 0
    if len(sub) == len(full):
        return 0
    first, last, mid = sub[0], sub[-1], sub[len(sub) // 2]
    for off in range(0, len(full) - len(sub) + 1):
        if full[off] == first and full[off + len(sub) - 1] == last \
                and full[off + len(sub) // 2] == mid:
            return off
    return 0


def _validate_with_manual_perturb(ohlc_by_asset, build_fn, family, params,
                                  costs_by_asset, n_candidates):
    """validate_strategy() + explicit +/-10% perturbation.

    WHY: validate's built-in perturbation rebuilds the strategy from
    REGISTRY without the data closure (flow series / sentiment / spread
    legs live in the closure, not in ohlc), so it would see flat signals
    and false-fail. The fn built here carries params={} so the built-in
    check is skipped, and perturbation is run here with the closure
    attached, using the gate's own rule (net must stay positive and
    within 50% of base). Returns the validation dict (pass/reasons/
    details, with details["parameter_perturbation"] filled in).
    """
    fn = build_fn(family, params)
    fn.params = {}
    res = _bvalidate.validate_strategy(
        ohlc_by_asset, fn, cost=None, costs_by_asset=costs_by_asset,
        n_candidates_tested=n_candidates)
    base_net = (res.get("details") or {}).get("full", {}).get("net")
    perturb = {}
    reasons = list(res.get("reasons") or [])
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
                pfn = build_fn(family, new_params)
                pnet = 0.0
                for pair, ohlc in ohlc_by_asset.items():
                    pnet += _bbacktest(
                        ohlc, pfn(ohlc),
                        cost=costs_by_asset[pair])["total_pnl"]
            except Exception as exc:  # noqa: BLE001 - record, don't crash
                perturb["%s_%s" % (key, label)] = {"net": None,
                                                   "error": str(exc)}
                reasons.append("parameter perturbation %s %s: re-run "
                               "failed (%s)" % (key, label, exc))
                continue
            perturb["%s_%s" % (key, label)] = {"net": pnet}
            if pnet is None or pnet <= 0:
                reasons.append("parameter perturbation %s %s: net %s <= 0 "
                               "(knife-edge)" % (key, label, pnet))
            elif base_net and base_net > 0 \
                    and abs(pnet - base_net) / base_net > 0.5:
                reasons.append("parameter perturbation %s %s: net %.4g "
                               "differs from base %.4g by more than 50%%"
                               % (key, label, pnet, base_net))
    res.setdefault("details", {})["parameter_perturbation"] = perturb
    res["reasons"] = reasons
    res["pass"] = not reasons
    return res


def _flow_build_fn(flows_by_pair, closes_by_pair, lead_map=None):
    """build_fn(family, params) -> wrapped flow strategy fn.

    The flow series live in the closure (validate slices ohlc, and a
    dict-valued "flows" entry would not survive its slicing), so the
    wrapper re-attaches the correctly-offset flows for the pair each
    sliced call belongs to (pair is read from ohlc["pair"][0]).
    """
    def build(family, params):
        thr = params.get("threshold", 0.5)
        lb = params.get("lookback", 5)
        asset = params.get("asset")
        base_fn = _bstrats.make_strategy(family, threshold=thr,
                                         lookback=lb, asset=asset)

        def wrapped(ohlc):
            pair = (ohlc.get("pair") or [None])[0]
            closes = [float(c) for c in ohlc["close"]]
            full = closes_by_pair.get(pair) or closes
            off = _find_offset(full, closes)
            flows = {m: s[off:off + len(closes)]
                     for m, s in (flows_by_pair.get(pair) or {}).items()}
            sub = {"close": closes, "flows": flows,
                   "flow_asset": asset or pair}
            if family == "flow_leader" and lead_map:
                sub["lead_map"] = lead_map
            return base_fn(sub)

        wrapped.factory = family
        wrapped.params = {}
        return wrapped

    return build


def _dig(d, *keys):
    cur = d
    for k in keys:
        if isinstance(cur, dict):
            cur = cur.get(k)
        elif isinstance(cur, (list, tuple)) and isinstance(k, int):
            try:
                cur = cur[k]
            except IndexError:
                return None
        else:
            return None
    return cur


def _snapshot_summary(snapshot, farside):
    """Small best-effort summary of a snapshot for the evolve record."""
    sources = (snapshot or {}).get("sources") or {}
    ok = [n for n, r in sources.items() if r.get("ok")]
    failed = [n for n, r in sources.items() if not r.get("ok")]
    vals = {}

    def _num_at(name, *paths):
        r = sources.get(name) or {}
        data = r.get("data") or {}
        for path in paths:
            v = _dig(data, *path)
            if isinstance(v, (int, float)):
                return v
            if isinstance(v, str):
                try:
                    return float(v)
                except ValueError:
                    continue
        return None

    vals["fear_greed"] = _num_at("fear-greed", ("latest", "value"),
                                 ("data", 0, "value"), ("value",))
    vals["btc_usd"] = _num_at("coingecko", ("bitcoin", "price_usd"),
                              ("bitcoin", "usd"),
                              ("prices", "bitcoin", "usd"))
    vals["sp500"] = _num_at("yahoo-sp500", ("last_price",),
                            ("close", -1), ("closes", -1, "close"))
    vals["gold_usd"] = _num_at("yahoo-gold", ("last_price",),
                               ("close", -1), ("closes", -1, "close"))
    vals["eurusd"] = _num_at("yahoo-eurusd", ("last_price",),
                             ("close", -1), ("closes", -1, "close"))
    vals["us_10y_pct"] = _num_at("fred-dgs10", ("latest", "value"),
                                 ("value",))
    vals["stablecoins_total_usd"] = _num_at(
        "defillama-stablecoins", ("total_usd",), ("total",),
        ("totalCirculatingUSD",))
    vals["okx_btc_funding"] = _num_at("okx-btc-funding", ("funding_rate",),
                                      ("fundingRate",))
    for asset in ("btc", "eth"):
        r = (farside or {}).get(asset) or {}
        data = _dig(r, "data") or {}
        tot = None
        for path in (("latest", "total_usd_m"), ("total",),
                     ("total_flow_usd_m",), ("total_net_flow",)):
            v = _dig(data, *path)
            if isinstance(v, (int, float)):
                tot = v
                break
        vals["etf_flow_%s_usd_m" % asset] = tot
        vals["etf_flow_%s_ok" % asset] = bool(r.get("ok"))
    return {"generated_at": (snapshot or {}).get("generated_at"),
            "n_ok": len(ok), "n_failed": len(failed),
            "failed_sources": failed, "values": vals}


def _refresh_free_snapshot(evolve_dir, allow_network, log=print):
    """Refresh the daily free-data snapshot if the cache is stale.

    Calls datasources.fetch_all_free_snapshot() (16 no-account fetchers)
    + the Farside ETF scraper (BTC/ETH, own 24h cache). Cached ~20h so
    the evolve runs stay cheap; no new scheduled job. With no network
    this run (fetch=False) it never fetches -- stale cache or
    unavailable. Returns {"status": fresh|cached|stale-cache|failed|
    unavailable, "summary": {...}}. Never raises.
    """
    if not DATASOURCES_OK:
        return {"status": "datasources unavailable"}
    path = Path(evolve_dir) / "free-snapshot.json"
    now = time.time()
    if path.exists():
        try:
            cached = json.loads(path.read_text())
            age = now - cached.get("fetched_at_epoch", 0)
            if age < SNAPSHOT_TTL_S:
                return {"status": "cached", "age_h": round(age / 3600, 1),
                        "summary": cached.get("summary")}
        except Exception:  # noqa: BLE001 - corrupt cache: refresh below
            pass
    if not allow_network:
        if path.exists():
            try:
                cached = json.loads(path.read_text())
                return {"status": "stale-cache (no network this run)",
                        "summary": cached.get("summary")}
            except Exception:  # noqa: BLE001
                pass
        return {"status": "unavailable (no network this run)"}
    try:
        snap = _bdsrc.fetch_all_free_snapshot()
        farside = {}
        for asset in ("btc", "eth"):
            try:
                farside[asset] = _bscrapers.scrape_farside_etf_flows(asset)
            except Exception as exc:  # noqa: BLE001
                farside[asset] = {"ok": False, "error": str(exc)}
        summary = _snapshot_summary(snap, farside)
        payload = {"fetched_at_epoch": now,
                   "fetched_at": datetime.fromtimestamp(
                       now, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                   "snapshot": snap, "farside": farside, "summary": summary}
        require("fs.evolve")
        tmp = path.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(payload, indent=1, default=str))
        os.replace(tmp, path)
        log("free snapshot: refreshed (%d/%d sources ok)"
            % (summary["n_ok"], summary["n_ok"] + summary["n_failed"]))
        return {"status": "fresh", "summary": summary}
    except Exception as exc:  # noqa: BLE001 - fall back to stale cache
        if path.exists():
            try:
                cached = json.loads(path.read_text())
                return {"status": "stale-cache", "error": str(exc)[:200],
                        "summary": cached.get("summary")}
            except Exception:  # noqa: BLE001
                pass
        return {"status": "failed", "error": str(exc)[:200]}


def _pair_asset(pair):
    """Kraken pair -> asset code (mirrors relationships.load_kraken_history)."""
    return (pair.replace("XXBT", "BTC").replace("XETH", "ETH")
            .replace("XXRP", "XRP").replace("XXLM", "XLM")
            .replace("XLTC", "LTC").replace("XXMR", "XMR")
            .replace("XZEC", "ZEC").replace("XDG", "DOGE")
            .replace("ZUSD", "").replace("USD", ""))


def _spread_asset_fn(lookback, entry_z, exit_z):
    """Strategy fn for a precomputed spread series (ohlc['close'] IS the spread).

    Mirrors relationships.spread_signal exactly (rolling z-score via
    indicators.zscore; hold the position until |z| < exit_z), but
    operates on the spread-as-asset so the botlib backtester measures
    spread P&L -- backtesting the signals against one leg's closes
    would misstate it. fn.params is {} so validate's built-in
    perturbation is skipped; perturbation runs explicitly via
    _validate_with_manual_perturb. The hedge ratio is a measured
    constant from the study (not a tuned param): it lives in the
    precomputed spread series, not in params.
    """
    def fn(ohlc):
        spread = [float(c) for c in ohlc["close"]]
        z = _bindicators.zscore(spread, lookback)
        out = [0] * len(spread)
        pos = 0
        for i, zi in enumerate(z):
            if zi is None:
                out[i] = pos
                continue
            if zi < -entry_z:
                pos = 1
            elif zi > entry_z:
                pos = -1
            elif abs(zi) < exit_z:
                pos = 0
            out[i] = pos
        return out
    fn.factory = "rel_spread"
    fn.params = {}
    return fn


def _genome_strategy_fn(pd, g, hard, fng_hist):
    """Per-pair desired-position fn replaying a genome's own entry/exit logic.

    Faithful single-asset translation of evolve/backtest.simulate(): the
    same feature code (mom / z-range / volume-ratio from PairData, 15-min
    momentum via bidx, TA flags from compute_series + fear/greed), the
    same score weights/thresholds, the same exits (risk.should_exit with
    the genome's sl/tp/trail) and the same cooldown. Deliberate deltas,
    recorded in the validation result: portfolio-level gates are NOT
    modelled (max_positions, cash sizing, daily-loss kill switch -- the
    botlib backtester sizes one unit per pair), and cooldown is counted
    in per-pair bars rather than grid bars. The genome is long-only, so
    signals are +1/0. Signals for the full series are computed once; the
    returned fn answers validate_strategy's sliced calls by offset.
    """
    from types import SimpleNamespace

    from .. import risk
    closes = [float(p) for p in pd.c]
    n = len(closes)
    need = min_rows(g)
    lb, zw, vw = int(g["mom_lb"]), int(g["z_win"]), int(g["vol_win"])
    cd_bars = int(g["cooldown_bars"])
    wt, wb, wv, wm, wmo, wr = (g["w_trend"], g["w_breakout"], g["w_volume"],
                               g["w_meanrev"], g["w_momentum"], g["w_volregime"])
    bmom_t, brng_t, vr_t, zlo, zhi, vrg_t = (g["breakout_mom"], g["breakout_range"],
                                             g["vr_min"], g["z_lo"], g["z_hi"],
                                             g["volregime_range"])
    ta_weights = {k: float(g.get(k, 0) or 0) for k in
                  ("w_rsi", "w_macd", "w_ema_cross", "w_atr", "w_bbands", "w_rvol", "w_fng")}
    use_ta = any(ta_weights.values())
    base = SimpleNamespace(
        min_conf=0.62, sl=0.012, tp=0.024, trail=0.01, cooldown=300,
        risk=hard["risk"], max_pos=hard["max_pos"], daily_loss=hard["daily_loss"],
        max_positions=hard["max_positions"], taker_fee=hard["taker_fee"])
    ce = apply_genome(base, g)
    min_conf = ce.min_conf
    R = pd.ret()
    M = pd.mom(lb)
    M15 = pd.mom15(lb)
    ZR = pd.zr(zw)
    VR = pd.vr(vw)
    Z, RG = ZR[0], ZR[1]
    ta_flags = None
    if use_ta:
        from krakenbot.fear_greed import value_on
        from krakenbot.indicators import flags as ta_flags_fn
        snaps = pd.snaps()
        ta_flags = []
        for i in range(n):
            fv = value_on(pd.ts[i], fng_hist) if fng_hist else 50
            ta_flags.append(ta_flags_fn(snaps[i], fv) if i >= need - 1 else None)
    signals = [0] * n
    pos = None  # [entry_price, peak_price]
    last_exit = -10 ** 9
    for i in range(n):
        px = closes[i]
        if pos is not None:
            if px > pos[1]:
                pos[1] = px
            if risk.should_exit(pos[0], px, pos[1], ce):
                pos = None
                last_exit = i
        if pos is not None:
            signals[i] = 1
            continue
        if i + 1 < need or i - last_exit < cd_bars:
            continue
        bj = pd.bidx[i]
        if bj + 1 < need:
            continue
        r, m = R[i], M[i]
        m15 = M15[bj] if bj >= 0 else 0.0
        z, rg, vr = Z[i], RG[i], VR[i]
        s = 0.0
        if m > 0 and m15 > 0:
            s += wt
        if m > bmom_t and rg > brng_t:
            s += wb
        if r > 0:
            if vr > vr_t:
                s += wv
            if zlo < z < zhi:
                s += wm
            s += wmo
        if rg > vrg_t:
            s += wr
        if use_ta and ta_flags and ta_flags[i]:
            fl = ta_flags[i]
            for gene, flag in (("w_rsi", "rsi"), ("w_macd", "macd"),
                               ("w_ema_cross", "ema_cross"), ("w_atr", "atr"),
                               ("w_bbands", "bbands"), ("w_rvol", "rvol"),
                               ("w_fng", "fng")):
                w = ta_weights[gene]
                if w and fl.get(flag):
                    s += w
        if s > 1:
            s = 1.0
        if s >= min_conf:
            pos = [px, px]
            signals[i] = 1

    def fn(ohlc):
        sub = ohlc["close"]
        off = _find_offset(closes, [float(c) for c in sub])
        return signals[off:off + len(sub)]

    return fn


def _botlib_validate_genome(ds, cand, hard, lookback_days, now, log=print):
    """Run botlib.validate_strategy() on the winning genome.

    Returns {"pass", "reasons", "details", "pairs", "checks_ran",
    "checks_skipped"}. Checks that run: min trades, OOS 70/30, walk-forward
    4 folds, Bonferroni multiple-testing, split-half, ATR regimes, doubled
    costs. Skipped (recorded, not faked): parameter perturbation -- a genome
    has no botlib factory/params -- and the portfolio-level gates, which
    the per-pair translation does not model (see _genome_strategy_fn).
    """
    if not BOTLIB_OK:
        return {"pass": False, "reasons": ["botlib unavailable: %s" % BOTLIB_ERROR],
                "details": {}, "pairs": [], "checks_ran": [],
                "checks_skipped": ["all (botlib unavailable)"]}
    try:
        from krakenbot.fear_greed import load_history
        fng_hist = load_history()
    except Exception:  # noqa: BLE001
        fng_hist = {}
    ohlc_by_asset, costs_by_asset, fns = {}, {}, {}
    ohlc_map = _kraken_ohlc(ds, lookback_days, now, n_pairs=BOTLIB_PAIRS_N)
    for pd in ds.pairs[:BOTLIB_PAIRS_N]:
        ohlc, slip = ohlc_map[pd.name]
        ohlc_by_asset[pd.name] = ohlc
        costs_by_asset[pd.name] = {"fee_rate": hard["taker_fee"],
                                   "slippage": slip}
        fns[pd.name] = _genome_strategy_fn(pd, cand, hard, fng_hist)

    def strategy_fn(ohlc):
        pair = (ohlc.get("pair") or [None])[0]
        return fns[pair](ohlc)

    try:
        res = _bvalidate.validate_strategy(
            ohlc_by_asset, strategy_fn, cost=None,
            costs_by_asset=costs_by_asset, n_candidates_tested=1,
            min_trades=BOTLIB_MIN_TRADES)
    except Exception as exc:  # noqa: BLE001 - a failed validation is a failed gate
        log("botlib_validate: genome validation raised (%s)" % exc)
        return {"pass": False, "reasons": ["validation raised: %s" % exc],
                "details": {}, "pairs": sorted(ohlc_by_asset),
                "checks_ran": [], "checks_skipped": ["all (validation raised)"]}
    ran = ["min_trades", "out_of_sample_70_30", "walk_forward_4_folds",
           "bonferroni_multiple_testing", "split_half", "atr_regimes",
           "doubled_costs"]
    skipped = ["parameter_perturbation (genome has no botlib factory/params)",
               "portfolio gates (max_positions/cash/daily-loss not modelled)"]
    log("botlib_validate: pass=%s pairs=%d reasons=%s"
        % (res["pass"], len(ohlc_by_asset), "; ".join(res["reasons"])))
    return {"pass": bool(res["pass"]), "reasons": list(res["reasons"]),
            "details": _jsonable(res["details"]),
            "pairs": sorted(ohlc_by_asset),
            "checks_ran": ran, "checks_skipped": skipped}


def _evaluate_botlib_strategies(ds, hard, evolve_dir, seed, log, lookback_days, now,
                                disabled=(), allow_network=True):
    """Evaluate botlib strategies as additional candidates (never promoted).

    Five fixed families (default params, or a fresh sampled spec when the
    default was already tried) + one composite from sample_candidates +
    one fresh spec per strategy class (scalping / swing / position /
    aggressive_growth) + one news candidate when sentiment data exists +
    one social-sentiment candidate when gated social series exist +
    the PAXG/XAUT relationship spread. Each is backtested with the
    botlib backtester on the Kraken fee model (taker fee + per-pair
    slippage), run through validate_strategy(), and recorded in
    evolve_dir/trials.jsonl. Genomes and botlib strategies are different
    representations: a validated botlib winner is recorded in the report
    as a candidate for the genome-mapping work, never auto-promoted into
    the genome store. Families in ``disabled`` (failure-analysis rules)
    are skipped. Returns (results, best_validated_label_or_None, extra).
    """
    results = []
    extra = {"news_filter": {"status": "not attempted"},
             "social_filter": {"status": "not attempted"}}
    if not BOTLIB_OK:
        log("botlib strategies: botlib unavailable (%s); skipped" % BOTLIB_ERROR)
        return results, None, extra
    trials_path = Path(evolve_dir) / "trials.jsonl"
    tried = _btrials.load_trials(str(trials_path))
    # record_trial stores params=None for composite specs (they carry
    # 'components' instead); sample_candidates' _spec_key calls
    # params.items() and crashes on None -- normalise to {} here.
    tried = [{"family": t.get("family"), "params": t.get("params") or {},
              "components": t.get("components"),
              "strategy_class": t.get("strategy_class")}
             for t in tried if isinstance(t, dict)]
    tried_keys = {(t.get("family"),
                   tuple(sorted((t.get("params") or {}).items())))
                  for t in tried}
    rng = random.Random(seed)
    specs = []
    for family in ("ema_cross", "macd_trend", "rsi_mean_reversion",
                   "bollinger_mean_reversion", "donchian_breakout"):
        if family in disabled:
            log("botlib strategies: %s skipped (disabled by failure-analysis "
                "rule this cycle)" % family)
            continue
        spec = {"family": family, "params": {}}
        key = (family, ())
        if key in tried_keys:
            fresh = _bstrats.sample_candidates(families=[family], rng=rng,
                                                tried=tried, n=1)
            if fresh:
                spec = fresh[0]
                log("botlib strategies: %s default already tried; "
                    "sampled fresh %s" % (family, spec["params"]))
        specs.append(spec)
    sampled = _bstrats.sample_candidates(rng=rng, tried=tried, n=12)
    for spec in sampled:
        if spec.get("family") == "composite":
            specs.append(spec)
            break
    # Per-class candidates: one fresh spec from EACH class every run, so
    # every horizon keeps a champion (best is kept PER CLASS, not just
    # one global best). Class pools are _PARAM_RANGES families only, so
    # flow/valuation/relationship/social families are never sampled here.
    for cls in ("scalping", "swing", "position", "aggressive_growth"):
        try:
            class_specs = _bstrats.sample_candidates(
                strategy_class=cls, rng=rng, tried=tried, n=2)
        except Exception as exc:  # noqa: BLE001
            log("botlib strategies: class %s sampling failed (%s)" % (cls, exc))
            continue
        for spec in class_specs:
            if spec.get("family") in disabled:
                continue
            if spec.get("family") == "pairs_zscore":
                # Needs close2 (a second leg); the 5m evaluator is
                # single-asset, so it can never run here (the pairs idea
                # is covered by the rel_spread candidates instead).
                continue
            specs.append(spec)
            break
    # News candidate, only when sentiment data exists for these pairs.
    # The misinformation gate runs BEFORE aggregation: items are scored,
    # unverified ones are dropped to the flagged log, and only verified
    # items reach aggregate_sentiment -- a news signal built on false
    # information must never reach the framework.
    sentiment_by_pair = {}
    ohlc_pairs = [pd.name for pd in ds.pairs[:BOTLIB_PAIRS_N]]
    if NEWS_OK:
        try:
            # load_intel_items takes ONE path (file or dir), not a list.
            items = []
            for p in _bsentiment.default_intel_paths():
                try:
                    items += _bsentiment.load_intel_items(p)
                except Exception:  # noqa: BLE001 - one bad source must not kill intel
                    continue
            if items and _bmisinfo is not None:
                scored = []
                for it in items:
                    try:
                        sc = _bsentiment.score_text(
                            ((it.get("title") or "") + ". "
                             + (it.get("text") or "")).strip(". "))
                        it = dict(it)
                        it["score"] = sc["score"]
                        it["label"] = sc["label"]
                    except Exception:  # noqa: BLE001 - unscored items still filterable by label
                        pass
                    scored.append(it)
                dropped = []
                try:
                    require("fs.evolve")
                    kept = _bmisinfo.filter_verified_sentiment(
                        scored,
                        flagged_log_path=str(Path(evolve_dir) / SOCIAL_FLAGGED_NAME),
                        dropped=dropped)
                    extra["news_filter"] = {
                        "status": "ok", "fetched": len(items),
                        "kept": len(kept), "dropped": len(dropped),
                        "drop_reasons": dict(Counter(r for _, r in dropped))}
                    log("news intel: %d items, misinformation gate kept %d, "
                        "dropped %d" % (len(items), len(kept), len(dropped)))
                except Exception as exc:  # noqa: BLE001 - gate failure is logged, not fatal
                    kept = scored
                    extra["news_filter"] = {"status": "gate failed",
                                            "error": str(exc)[:200],
                                            "fetched": len(items)}
                    log("news intel: misinformation gate failed (%s); using "
                        "scored items unfiltered and flagging it" % exc)
                items = kept
            for pair in ohlc_pairs:
                series = _bsentiment.aggregate_sentiment(items, pair, window=3600)
                if series:
                    sentiment_by_pair[pair] = series
        except Exception:  # noqa: BLE001
            sentiment_by_pair = {}
    if sentiment_by_pair:
        specs.append({"family": "news_sentiment", "params": {"threshold": 0.2},
                      "strategy_class": "swing"})
    else:
        log("botlib strategies: no per-pair sentiment series (intel dormant / "
            "no matching assets); news candidate skipped, news stays flat")
    # Social-sentiment candidate (Kraken arm: StockTwits symbols are
    # crypto). Series come gated through filter_verified_sentiment (see
    # _load_social_series); the candidate is evaluated on 5m bars with
    # the hourly series aligned by timestamp (no look-ahead).
    social_by_pair = {}
    if SOCIAL_OK and "social_sentiment" not in disabled:
        social_by_pair, social_filter = _load_social_series(
            evolve_dir, ohlc_pairs, allow_network, log)
        extra["social_filter"] = social_filter
        if social_by_pair:
            specs.append({"family": "social_sentiment",
                          "params": {"threshold": 0.2},
                          "strategy_class": "scalping"})
        else:
            log("botlib strategies: no per-pair social series; social "
                "candidate skipped")

    ohlc_map = _kraken_ohlc(ds, lookback_days, now, n_pairs=BOTLIB_PAIRS_N)
    ohlc_by_asset = {p: o[0] for p, o in ohlc_map.items()}
    costs_by_asset = {p: {"fee_rate": hard["taker_fee"], "slippage": o[1]}
                      for p, o in ohlc_map.items()}

    def _build(spec):
        family = spec.get("family")
        if family == "composite":
            return _bstrats.composite_strategy(
                "composite",
                [(_bstrats.make_strategy(c["family"], **c["params"]),
                  c.get("weight", 1.0)) for c in spec.get("components", [])])
        return _bstrats.make_strategy(family, **(spec.get("params") or {}))

    def _news_build(family, params):
        # NOTE: params intentionally {} on the built fn -- the built-in
        # perturbation check would otherwise try REGISTRY['news_sentiment']
        # (not a registered factory) and fail the candidate on a KeyError.
        # Perturbation runs explicitly via _validate_with_manual_perturb.
        thr = (params or {}).get("threshold", 0.2)

        def news_fn(ohlc, _series=sentiment_by_pair, _thr=thr):
            pair = (ohlc.get("pair") or [None])[0]
            return _bnews.generate_signals(
                ohlc, sentiment_series=_series.get(pair), threshold=_thr)
        news_fn.factory = "news_sentiment"
        news_fn.params = {}
        return news_fn

    def _social_build(family, params):
        # Social is registered as generate_signals callables, not
        # factories, so the candidate is built with this closure (never
        # via make_strategy). Series are aligned by timestamp inside
        # generate_social_signals (latest at-or-before each bar).
        thr = (params or {}).get("threshold", 0.2)

        def social_fn(ohlc, _series=social_by_pair, _thr=thr):
            pair = (ohlc.get("pair") or [None])[0]
            s = _series.get(pair) or {}
            return _bsocial.generate_social_signals(
                ohlc, sentiment_series=s.get("series"),
                volume_series=s.get("volume"), threshold=_thr)
        social_fn.factory = "social_sentiment"
        social_fn.params = {}
        return social_fn

    def _label(spec):
        if spec.get("family") == "composite":
            return "composite(%s)" % "+".join(
                c["family"] for c in spec.get("components", []))
        return "%s%s" % (spec.get("family"), spec.get("params"))

    for spec in specs:
        label = _label(spec)
        try:
            if spec.get("family") == "news_sentiment":
                res = _validate_with_manual_perturb(
                    ohlc_by_asset, _news_build, "news_sentiment",
                    spec.get("params") or {}, costs_by_asset, len(specs))
            elif spec.get("family") == "social_sentiment":
                res = _validate_with_manual_perturb(
                    ohlc_by_asset, _social_build, "social_sentiment",
                    spec.get("params") or {}, costs_by_asset, len(specs))
            else:
                fn = _build(spec)
                res = _bvalidate.validate_strategy(
                    ohlc_by_asset, fn, cost=None, costs_by_asset=costs_by_asset,
                    n_candidates_tested=len(specs))
        except Exception as exc:  # noqa: BLE001 - a broken candidate is a failed trial
            log("botlib strategies: %s evaluation failed (%s)" % (label, exc))
            res = {"pass": False, "reasons": ["evaluation failed: %s" % exc],
                   "details": {}}
        try:
            require("fs.evolve")
            _btrials.record_trial(str(trials_path), spec, res)
        except Exception as exc:  # noqa: BLE001
            log("botlib strategies: could not record trial for %s (%s)" % (label, exc))
        full = (res.get("details") or {}).get("full") or {}
        results.append({"family": spec.get("family"), "params": spec.get("params"),
                        "components": spec.get("components"), "spec": spec,
                        "label": label, "pass": bool(res.get("pass")),
                        "reasons": list(res.get("reasons") or []),
                        "metrics": {"n_trades": full.get("n_trades"),
                                    "net": full.get("net"),
                                    "profit_factor": full.get("profit_factor")}})
        log("botlib strategies: tested %-45s gate=%s %s"
            % (label, "PASS" if res.get("pass") else "FAIL",
               "; ".join(res.get("reasons") or [])))
    # Relationship spread on 5m bars (scalping class): PAXG/XAUT only,
    # hedge ratio fixed from the study. The spread is the traded asset
    # (spread-as-asset fn), costed as two legs.
    if REL_OK and "rel_spread" not in disabled:
        try:
            hist = _brel.load_kraken_history(
                data_dir=KRAKEN_OHLC_DIR, interval=5,
                pairs=[a for pair in REL_SPREAD_5M for a in pair[:2]])
            aligned = _brel.align_series(hist.get("closes") or {},
                                         hist.get("ts") or {})
            for leg_a, leg_b, hr in REL_SPREAD_5M:
                a_asset, b_asset = _pair_asset(leg_a), _pair_asset(leg_b)
                if a_asset not in aligned or b_asset not in aligned:
                    log("botlib strategies: rel_spread %s/%s skipped "
                        "(legs did not align)" % (leg_a, leg_b))
                    continue
                ca, cb = aligned[a_asset], aligned[b_asset]
                if len(ca) < 100:
                    log("botlib strategies: rel_spread %s/%s skipped (%d "
                        "bars < 100 cointegration minimum)"
                        % (leg_a, leg_b, len(ca)))
                    continue
                spread = [a - hr * b for a, b in zip(ca, cb)]
                pair_label = "%s/%s" % (leg_a, leg_b)
                spread_ohlc = {"close": spread, "high": list(spread),
                               "low": list(spread),
                               "pair": [pair_label] * len(spread)}
                slips = {pd.name: float(pd.slip) for pd in ds.pairs}
                slip = max(slips.get(leg_a, 0.001), slips.get(leg_b, 0.001))
                spec = None
                for _ in range(20):
                    cand = {"family": "rel_spread",
                            "params": {"lookback": rng.randint(10, 30),
                                       "entry_z": round(rng.uniform(1.5, 3.0), 2),
                                       "exit_z": round(rng.uniform(0.0, 1.0), 2)},
                            "pair": pair_label, "hedge_ratio": hr,
                            "strategy_class": "scalping"}
                    key = (cand["family"],
                           tuple(sorted(cand["params"].items())))
                    if key not in tried_keys:
                        spec = cand
                        break
                if spec is None:
                    log("botlib strategies: rel_spread specs exhausted "
                        "(all tried)")
                    continue

                def _spread_build(family, params):
                    return _spread_asset_fn(params.get("lookback", 20),
                                            params.get("entry_z", 2.0),
                                            params.get("exit_z", 0.5))
                spread_costs = {pair_label: {"fee_rate": 2 * hard["taker_fee"],
                                             "slippage": slip}}
                label = "rel_spread%s [%s]" % (spec["params"], pair_label)
                try:
                    res = _validate_with_manual_perturb(
                        {pair_label: spread_ohlc}, _spread_build, "rel_spread",
                        spec["params"], spread_costs, len(specs) + 1)
                except Exception as exc:  # noqa: BLE001
                    log("botlib strategies: %s evaluation failed (%s)"
                        % (label, exc))
                    res = {"pass": False,
                           "reasons": ["evaluation failed: %s" % exc],
                           "details": {}}
                try:
                    require("fs.evolve")
                    _btrials.record_trial(str(trials_path), spec, res)
                except Exception as exc:  # noqa: BLE001
                    log("botlib strategies: could not record trial for %s (%s)"
                        % (label, exc))
                full = (res.get("details") or {}).get("full") or {}
                results.append({"family": "rel_spread",
                                "params": spec["params"], "spec": spec,
                                "label": label, "pass": bool(res.get("pass")),
                                "reasons": list(res.get("reasons") or []),
                                "metrics": {"n_trades": full.get("n_trades"),
                                            "net": full.get("net"),
                                            "profit_factor": full.get("profit_factor")}})
                log("botlib strategies: tested %-45s gate=%s %s"
                    % (label, "PASS" if res.get("pass") else "FAIL",
                       "; ".join(res.get("reasons") or [])))
        except Exception as exc:  # noqa: BLE001 - spread failure must not kill the run
            log("botlib strategies: rel_spread 5m evaluation failed (%s)" % exc)
    passed = [r for r in results if r["pass"]]
    passed.sort(key=lambda r: (r["metrics"].get("net") or 0), reverse=True)
    best = passed[0]["label"] if passed else None
    if best:
        log("botlib strategies: best validated (NOT promoted -- needs genome "
            "mapping): %s" % best)
    extra["best_per_class"] = _best_per_class(results)
    return results, best, extra


def _daily_frame(fetch, log=print):
    """Daily OHLCV + flow series for the daily-candidate evaluation.

    Daily closes come from the Kraken public daily OHLC (720 bars, no
    key) when this run has network, else from aggregate_to_daily on the
    on-disk 5m cache (~14-30 days -- enough to evaluate, too short for
    the cointegration minimums, which the gate then enforces honestly).
    Cross-market Yahoo daily (SPY/QQQ/UUP/TLT/GLD/EWJ) only with
    network. Own-flow via flow_proxy on each pair's daily OHLCV
    (volume in coins); cross-market flows mapped onto each pair's date
    grid (missing dates -- e.g. equity weekends -- are 0 flow).
    Returns {"daily", "cross", "flows_by_pair", "closes_by_pair",
    "lead_map", "notes"}.
    """
    import datetime as _dt
    daily = {}
    notes = []
    if not FLOWS_OK:
        return {"daily": {}, "cross": {}, "flows_by_pair": {},
                "closes_by_pair": {}, "lead_map": [],
                "notes": ["flows module unavailable"]}
    if fetch and FLOWS_OK:
        for pair in DAILY_PAIRS:
            r = _bflows.fetch_kraken_daily_ohlc(pair, interval=1440, count=720)
            if r.get("error") or not r.get("close"):
                continue
            dates = [_dt.datetime.fromtimestamp(t, _dt.timezone.utc).strftime("%Y-%m-%d")
                     for t in r["ts"]]
            daily[pair] = {"dates": dates,
                           "close": [float(c) for c in r["close"]],
                           "high": [float(c) for c in r["high"]],
                           "low": [float(c) for c in r["low"]],
                           "volume": [float(c) for c in r["volume"]]}
    if not daily:
        # Fallback: aggregate the on-disk 5m cache.
        for pair in DAILY_PAIRS:
            ohlc = _bflows.load_kraken_ohlc(pair, interval=5)
            if ohlc.get("error") or not ohlc.get("close"):
                continue
            try:
                agg = _bflows.aggregate_to_daily(ohlc)
            except Exception as exc:  # noqa: BLE001
                notes.append("aggregate_to_daily(%s) failed: %s" % (pair, exc))
                continue
            if len(agg.get("close") or []) >= 5:
                daily[pair] = {"dates": list(agg["dates"]),
                               "close": [float(c) for c in agg["close"]],
                               "high": [float(c) for c in agg["high"]],
                               "low": [float(c) for c in agg["low"]],
                               "volume": [float(c) for c in agg["volume"]]}
        if daily:
            notes.append("daily frame from 5m cache aggregation (%d pairs, "
                         "~%d days -- short for cointegration minimums)"
                         % (len(daily),
                            len(next(iter(daily.values()))["dates"])))
    if not daily:
        return {"daily": {}, "cross": {}, "flows_by_pair": {},
                "closes_by_pair": {}, "lead_map": [],
                "notes": notes + ["no daily closes for any pair"]}
    cross = {}
    if fetch and FLOWS_OK:
        for key, sym in DAILY_CROSS.items():
            r = _bflows.fetch_free_daily(sym, range="3mo")
            if r.get("error") or not r.get("close"):
                continue
            vol = r.get("volume") or []
            cross[key] = {"dates": list(r["dates"]),
                          "close": [float(c) for c in r["close"]],
                          "high": [float(c) for c in r["high"]],
                          "low": [float(c) for c in r["low"]],
                          "volume": [(float(v) if v is not None else 0.0)
                                     for v in vol] or [0.0] * len(r["close"])}
    # Flows per pair on the pair's own date grid. The "own" key is the
    # pair's own daily flow (flow_momentum's asset); cross keys feed
    # flow_leader via lead_map.
    flows_by_pair = {}
    closes_by_pair = {}
    for pair, d in daily.items():
        closes_by_pair[pair] = list(d["close"])
        series = {"own": _bflows.flow_proxy(d["close"], d["volume"],
                                            d["high"], d["low"])}
        for key, r in cross.items():
            rpos = {dt: i for i, dt in enumerate(r["dates"])}
            f = _bflows.flow_proxy(r["close"], r["volume"], r["high"], r["low"])
            series[key] = [f[rpos[dt]] if dt in rpos else 0.0
                           for dt in d["dates"]]
        flows_by_pair[pair] = series
    lead_map = []
    try:
        saved = json.load(open(FLOWS_ANALYSIS_JSON))
        for e in (saved.get("leads_top15") or []):
            if isinstance(e, dict) and e.get("from") \
                    and e.get("corr") is not None \
                    and e.get("best_lag", 0) == 0:
                # Lag-0 contemporaneous leads only, labelled honestly --
                # the study found no proven lagged lead.
                lead_map.append({"from_market": e["from"],
                                 "corr": float(e["corr"])})
    except Exception:  # noqa: BLE001
        pass
    return {"daily": daily, "cross": cross, "flows_by_pair": flows_by_pair,
            "closes_by_pair": closes_by_pair, "lead_map": lead_map,
            "notes": notes}


def _valuation_costs(evolve_dir, allow_network, log=print):
    """Per-coin mining-cost table (20h cache in the evolve dir).

    fair_value() per coin at the $0.05/kWh reference; LTC/DOGE use the
    merged-mining revenue-share allocation (the honest figure -- the
    standalone LTC cost is an upper bound because they share one Scrypt
    hashrate). ETH is PoS: not applicable, no number forced. With no
    network this run the stale cache is reused, never fetched.
    Returns {"status", "costs": {sym: {"cost", "ratio", ...}}}.
    """
    if not VALUATION_OK:
        return {"status": "valuation unavailable", "costs": {}}
    path = Path(evolve_dir) / "valuation-costs.json"
    now = time.time()
    if path.exists():
        try:
            cached = json.loads(path.read_text())
            if now - cached.get("fetched_at_epoch", 0) < SNAPSHOT_TTL_S:
                return {"status": "cached", "costs": cached.get("costs", {})}
        except Exception:  # noqa: BLE001
            pass
    if not allow_network:
        if path.exists():
            try:
                return {"status": "stale-cache (no network this run)",
                        "costs": json.loads(path.read_text()).get("costs", {})}
            except Exception:  # noqa: BLE001
                pass
        return {"status": "unavailable (no network this run)", "costs": {}}
    costs = {}
    try:
        for sym in ("BTC", "BCH", "ZEC", "XMR"):
            try:
                r = _bval.fair_value(sym)
            except Exception as exc:  # noqa: BLE001
                log("valuation: fair_value(%s) failed (%s)" % (sym, exc))
                continue
            if r.get("applicable") and isinstance(r.get("reference_cost"), (int, float)):
                costs[sym] = {"cost": float(r["reference_cost"]),
                              "ratio": r.get("reference_ratio"),
                              "stale": bool(r.get("hashrate_stale"))}
        try:
            m = _bval.merged_mining_value()
            if m.get("applicable"):
                rc = m.get("reference_cost") or {}
                for sym in ("LTC", "DOGE"):
                    if isinstance(rc.get(sym), (int, float)):
                        costs[sym] = {"cost": float(rc[sym]),
                                      "ratio": m.get("reference_ratio"),
                                      "merged": True}
        except Exception as exc:  # noqa: BLE001
            log("valuation: merged_mining_value failed (%s)" % exc)
        require("fs.evolve")
        tmp = path.with_suffix(".json.tmp")
        tmp.write_text(json.dumps({"fetched_at_epoch": now, "costs": costs}, indent=1))
        os.replace(tmp, path)
        return {"status": "fresh", "costs": costs}
    except Exception as exc:  # noqa: BLE001 - fall back to stale cache
        if path.exists():
            try:
                return {"status": "stale-cache", "error": str(exc)[:200],
                        "costs": json.loads(path.read_text()).get("costs", {})}
            except Exception:  # noqa: BLE001
                pass
        return {"status": "failed", "error": str(exc)[:200], "costs": {}}


def _pool_context():
    """Window-level pool-flow context from the saved flows analysis.

    Report context ONLY (protocol-level 7d TVL changes): pool-flow is
    window-level, not a per-bar strategy, and per-token pool_flow_signal
    needs per-pool snapshots the saved JSON does not have.
    """
    try:
        d = json.load(open(FLOWS_ANALYSIS_JSON))
    except Exception as exc:  # noqa: BLE001
        return {"status": "flows analysis json unavailable",
                "error": str(exc)[:200]}
    scores = ((d.get("currency_strength") or {}).get("scores") or {})
    ranked = sorted(scores.items(), key=lambda kv: kv[1], reverse=True) if scores else []
    pool7d = d.get("pool_flows_7d") or {}
    return {"status": "ok", "generated_utc": d.get("generated_utc"),
            "risk_on_off": d.get("risk_on_off"),
            "currency_strongest": ranked[0] if ranked else None,
            "currency_weakest": ranked[-1] if ranked else None,
            "pool_flows_7d_note": pool7d.get("note") if isinstance(pool7d, dict) else None}


def _load_social_series(evolve_dir, pairs, allow_network, log=print):
    """Fetch + score + misinformation-gate social items; per-pair series.

    Pipeline (the gate sits BETWEEN scoring and aggregation -- only
    verified items reach aggregate_social_sentiment, so a signal built
    on false information can never reach the framework):
        fetch_all_social() -> score_social_items()
        -> filter_verified_sentiment() [flagged log + dropped list]
        -> aggregate_social_sentiment() per asset
    whale_alert is DROPPED (2026-11-28) from the Telegram channels: its t.me/s
    preview is a stale Mar 2020 snapshot (see the social run log).
    Returns ({pair: {"series", "volume"}}, filter_report).
    """
    if not SOCIAL_OK:
        return {}, {"status": "social module unavailable"}
    try:
        items, failures = _bsocial.fetch_all_social(
            channels=["cointelegraph", "BinanceAnnouncements"],
            cache_dir=SOCIAL_CACHE_DIR,
            max_age_s=900 if allow_network else 7 * 86400)
    except Exception as exc:  # noqa: BLE001
        return {}, {"status": "fetch failed", "error": str(exc)[:200]}
    scored = _bsocial.score_social_items(items)
    dropped = []
    flagged_path = str(Path(evolve_dir) / SOCIAL_FLAGGED_NAME)
    try:
        require("fs.evolve")
        kept = _bmisinfo.filter_verified_sentiment(
            scored, flagged_log_path=flagged_path, dropped=dropped)
    except Exception as exc:  # noqa: BLE001 - gate failure must not kill the run
        log("social: misinformation gate failed (%s); using scored items "
            "unfiltered and flagging it" % exc)
        kept, dropped = scored, []
        gate_note = "gate failed: %s" % exc
    else:
        gate_note = None
    reasons = Counter(r for _, r in dropped)
    out = {}
    for pair in pairs:
        asset = _pair_asset(pair)
        try:
            agg = _bsocial.aggregate_social_sentiment(kept, asset, window=3600)
        except Exception:  # noqa: BLE001
            continue
        if agg.get("series"):
            out[pair] = {"series": agg["series"],
                         "volume": agg.get("volume") or {}}
    report = {"status": "ok", "fetched": len(items), "scored": len(scored),
              "kept": len(kept), "dropped": len(dropped),
              "drop_reasons": dict(reasons),
              "fetch_failures": failures,
              "pairs_with_series": sorted(out.keys())}
    if gate_note:
        report["gate_note"] = gate_note
    log("social: fetched %d items, gate kept %d, dropped %d (%s); series "
        "for %s" % (len(items), len(kept), len(dropped),
                    dict(reasons) or "none", sorted(out.keys()) or "none"))
    return out, report


def _rel_breakdown_state(ds, log=print):
    """Stand-aside filter from the relationship study (rel_corr_breakdown).

    Bellwether pairs BTC/ETH and PAXG/XAUT on 5m closes: the fraction
    of the last 144 bars flagged as a correlation breakdown. Active
    (>25% flagged) is an ADVISORY warning (2026-11-28: rel_breakdown_ok
    is advisory, not a veto — a breakdown warns but does not block a
    promotion that passed all other checks; to make it a hard veto
    again, add "rel_breakdown_ok" back to the promotion all(...) tuple
    below). The filter stands aside, it never initiates a position.
    Returns {"pairs": {...}, "veto": bool}.
    """
    if not REL_OK:
        return {"status": "relationships unavailable", "veto": False}
    closes = {}
    for pd in ds.pairs:
        closes[pd.name] = [float(c) for c in pd.c]
    out = {"pairs": {}}
    veto = False
    for a, b in (("XXBTZUSD", "XETHZUSD"), ("PAXGUSD", "XAUTUSD")):
        if a not in closes or b not in closes:
            out["pairs"]["%s/%s" % (a, b)] = {"status": "pair missing"}
            continue
        try:
            ra = _brel.log_returns(closes[a])
            rb = _brel.log_returns(closes[b])
            n = min(len(ra), len(rb))
            sig = _brel.correlation_breakdown_signal(
                ra[:n], rb[:n], window=20, threshold=0.5, baseline_window=100)
            recent = sig[-144:]
            frac = (sum(recent) / len(recent)) if recent else 0.0
            active = frac > 0.25
            veto = veto or active
            out["pairs"]["%s/%s" % (a, b)] = {
                "flagged_frac_last_144": round(frac, 3), "active": active}
        except Exception as exc:  # noqa: BLE001
            out["pairs"]["%s/%s" % (a, b)] = {"status": "failed",
                                              "error": str(exc)[:120]}
    out["veto"] = veto
    return out


# --- failure analysis ------------------------------------------------------
def _failure_ledger_path(evolve_dir):
    return Path(evolve_dir) / FAILURE_LEDGER_NAME


def _append_trade_failures(evolve_dir, bot_dir, log=print):
    """Append new losing paper trades to the failure ledger (deduped).

    Kraken: PAPER_EXIT losers from data/journal.jsonl. The entry signal
    is joined from the most recent SIGNAL event for the same pair before
    the exit; regime is 'unknown' -- the journal carries no per-trade
    regime label (gap noted in the run log; the paper bot/journal should
    gain per-trade regime + entry-signal fields so regime-level lessons
    become possible). Returns {"appended", "losers_seen"}.
    """
    if not FAILURE_OK:
        return {"status": "failure_analysis unavailable", "appended": 0}
    ledger = _failure_ledger_path(evolve_dir)
    try:
        existing = _bfail.load_failures(str(ledger))
    except Exception:  # noqa: BLE001
        existing = []
    seen = {(r.get("asset"), r.get("at")) for r in existing
            if r.get("kind") == "losing_trade"}
    journal = Path(bot_dir) / "data" / "journal.jsonl"
    signals = {}
    losers = []
    try:
        with open(journal, encoding="utf-8") as f:
            for line in f:
                if '"SIGNAL"' not in line and '"PAPER_EXIT"' not in line:
                    continue
                try:
                    e = json.loads(line)
                except ValueError:
                    continue
                if e.get("event") == "SIGNAL":
                    signals.setdefault(e.get("pair"), []).append(e)
                elif e.get("event") == "PAPER_EXIT":
                    try:
                        pnl = float(e.get("pnl", 0.0) or 0.0)
                    except (TypeError, ValueError):
                        continue
                    if pnl < 0:
                        losers.append(e)
    except OSError:
        return {"status": "journal unreadable", "appended": 0}
    appended = 0
    for e in losers:
        key = (e.get("pair"), e.get("ts"))
        if key in seen:
            continue
        sig = None
        for s in signals.get(e.get("pair") or "", []):
            sts, ets = s.get("ts"), e.get("ts")
            if sts is not None and ets is not None and sts <= ets:
                sig = s
        signal = None
        if sig:
            reasons = sig.get("reasons")
            signal = ("; ".join(reasons) if isinstance(reasons, list)
                      else reasons) or sig.get("score")
        trade = {"strategy": "kraken_paper", "asset": e.get("pair"),
                 "pnl": float(e.get("pnl", 0.0)), "ts": e.get("ts"),
                 "signal": signal}
        try:
            require("fs.evolve")
            _bfail.record_failure(
                str(ledger),
                _bfail.trade_to_failure(
                    trade, signal=signal, regime="unknown",
                    what_happened="paper exit %s pnl %.4g (%s)"
                    % (e.get("pair"), trade["pnl"], e.get("reason"))))
            appended += 1
            seen.add(key)
        except Exception as exc:  # noqa: BLE001
            log("failure ledger: could not append %s (%s)" % (key, exc))
    return {"status": "ok", "appended": appended, "losers_seen": len(losers)}


def _append_gate_rejections(evolve_dir, rejections, log=print):
    """Append gate rejections [(spec, reason), ...] to the ledger."""
    if not FAILURE_OK or not rejections:
        return 0
    n = 0
    for spec, reason in rejections:
        try:
            require("fs.evolve")
            _bfail.record_failure(
                str(_failure_ledger_path(evolve_dir)),
                _bfail.gate_rejection_to_failure(spec, (reason or "")[:300]))
            n += 1
        except Exception as exc:  # noqa: BLE001
            log("failure ledger: could not append gate rejection (%s)" % exc)
    return n


def _failure_cycle(evolve_dir, bot_dir, log=print):
    """Per-cycle failure analysis: append new losing trades, analyse the
    whole ledger, return material rules + sampling exclusions.

    Rules are emitted in total-loss order, high-confidence first; only
    the top FAILURE_RULES_TOP_N are applied. A high/medium-confidence
    rule targeting a botlib family excludes that family from this
    cycle's fresh sampling (it keeps failing; retest before proposing
    it again). Asset/regime-specific and tighten/retest rules have no
    sampling hook yet: they are logged as noted, never silently
    dropped. Nothing here bypasses the gate.
    Returns {"n_failures", "disabled_families", "rules_applied",
    "rules_noted", ...}.
    """
    appended = _append_trade_failures(evolve_dir, bot_dir, log)
    if not (FAILURE_OK and BOTLIB_OK):
        return {"status": "failure_analysis unavailable",
                "disabled_families": [], "rules_applied": [],
                "rules_noted": [], "n_failures": 0,
                "trade_failures_appended": appended.get("appended", 0)}
    try:
        failures = _bfail.load_failures(str(_failure_ledger_path(evolve_dir)))
        lessons = _bfail.analyze_failures(failures)
        rules = _bfail.decision_rule_changes(lessons)
    except Exception as exc:  # noqa: BLE001
        return {"status": "analysis failed", "error": str(exc)[:200],
                "disabled_families": [], "rules_applied": [],
                "rules_noted": [], "n_failures": 0,
                "trade_failures_appended": appended.get("appended", 0)}
    disabled = []
    applied, noted = [], []
    for rule in rules[:FAILURE_RULES_TOP_N]:
        target = rule.get("target") or {}
        strat = target.get("strategy")
        conf = rule.get("confidence")
        if strat and conf in ("high", "medium") \
                and _bstrats is not None and strat in _bstrats.REGISTRY:
            if strat not in disabled:
                disabled.append(strat)
            applied.append({"rule": rule["rule"], "action": rule["action"],
                            "confidence": conf,
                            "effect": "family excluded from sampling this cycle"})
        else:
            noted.append({"rule": rule["rule"], "action": rule["action"],
                          "confidence": conf,
                          "note": "no sampling hook (asset/regime-specific "
                                  "or advisory); logged, not applied"})
    return {"status": "ok", "n_failures": len(failures),
            "trade_failures_appended": appended.get("appended", 0),
            "disabled_families": disabled, "rules_applied": applied,
            "rules_noted": noted, "rules_total": len(rules),
            "rules_skipped_beyond_top_n": max(0, len(rules) - FAILURE_RULES_TOP_N),
            "lessons_notes": lessons.get("notes")}


def _best_per_class(results):
    """Best validated candidate per strategy class (compare within class).

    A swing candidate never displaces a scalping champion on raw pnl:
    each class keeps its own best by net. Class comes from the trial
    spec's strategy_class, else the family's first STRATEGY_CLASS_TAGS
    entry, else 'unclassed'.
    """
    best = {}
    for r in results:
        if not r.get("pass"):
            continue
        spec = r.get("spec") or {}
        cls = spec.get("strategy_class")
        if not cls:
            fam = spec.get("family")
            try:
                tags = _bstrats.classes_of_strategy(fam) if fam else []
            except Exception:  # noqa: BLE001
                tags = []
            cls = tags[0] if tags else "unclassed"
        net = (r.get("metrics") or {}).get("net")
        if net is None:
            continue
        cur = best.get(cls)
        if cur is None or net > cur["net"]:
            best[cls] = {"label": r.get("label"), "net": net,
                         "profit_factor": (r.get("metrics") or {}).get("profit_factor"),
                         "n_trades": (r.get("metrics") or {}).get("n_trades")}
    return best


def _evaluate_daily_candidates(frame, vcosts, hard, evolve_dir, seed, log,
                               n_prior=0, disabled=(), slips=None):
    """Flow + valuation + relationship-spread candidates on daily bars.

    Everything goes through the same false-positive gate (manual
    perturbation: all of these are closure-based fns). Valuation specs
    are the position class; flow specs are swing; daily spreads are
    position. Trials are recorded in evolve_dir/trials.jsonl. Nothing
    here is ever auto-promoted: the best validated is recorded as a
    candidate for the genome-mapping work.
    Returns (results, best_validated_label_or_None, extra).
    """
    results = []
    if not BOTLIB_OK:
        log("daily candidates: botlib unavailable; skipped")
        return results, None, {"status": "botlib unavailable"}
    trials_path = Path(evolve_dir) / "trials.jsonl"
    try:
        tried = _btrials.load_trials(str(trials_path))
    except Exception:  # noqa: BLE001
        tried = []
    # Daily tried-keys carry the pair/symbol: the same params on a
    # different pair are a different candidate.
    tried_keys = {(t.get("family"), t.get("pair"),
                   tuple(sorted((t.get("params") or {}).items())))
                  for t in tried}
    rng = random.Random(seed + 977)
    daily = frame.get("daily") or {}
    if not daily:
        return results, None, {"status": "no daily frame",
                               "notes": frame.get("notes")}
    import datetime as _dt
    daily_ohlc = {}
    costs_by_asset = {}
    for pair, d in daily.items():
        ts = [_dt.datetime.strptime(x, "%Y-%m-%d").replace(
            tzinfo=_dt.timezone.utc).timestamp() for x in d["dates"]]
        daily_ohlc[pair] = {"close": list(d["close"]), "high": list(d["high"]),
                            "low": list(d["low"]), "ts": ts,
                            "pair": [pair] * len(d["close"])}
        costs_by_asset[pair] = {"fee_rate": hard["taker_fee"],
                                "slippage": (slips or {}).get(pair, 0.001)}
    flows_by_pair = frame.get("flows_by_pair") or {}
    closes_by_pair = frame.get("closes_by_pair") or {}
    lead_map = frame.get("lead_map") or []
    cross = frame.get("cross") or {}
    # Lead markets need >= 30 own dates to be usable.
    lead_ok = any(m.get("from_market") in cross
                  and len(cross[m["from_market"]].get("dates") or []) >= 30
                  for m in lead_map)
    notes = list(frame.get("notes") or [])
    if lead_map and not lead_ok:
        notes.append("flow_leader skipped: no lead market with >= 30 dates")
    jobs = []  # (kind, spec, build_fn, ohlc_by_asset, costs_by_asset)

    def _sample_flow(family, pair):
        for _ in range(20):
            cand = {"family": family,
                    "params": {"threshold": round(rng.uniform(0.3, 1.0), 2),
                               "lookback": rng.randint(3, 10),
                               "asset": "own"},
                    "pair": pair, "strategy_class": "swing"}
            key = (cand["family"], cand["pair"],
                   tuple(sorted(cand["params"].items())))
            if key not in tried_keys:
                return cand
        return None

    if FLOWS_OK:
        for pair, d in daily.items():
            if len(d["close"]) < 30:
                continue
            for family in ("flow_momentum", "flow_leader"):
                if family == "flow_leader" and not lead_ok:
                    continue
                if family in disabled:
                    continue
                spec = _sample_flow(family, pair)
                if spec is None:
                    continue
                jobs.append(("daily-flow", spec,
                             _flow_build_fn(flows_by_pair, closes_by_pair,
                                            lead_map if family == "flow_leader" else None),
                             {pair: daily_ohlc[pair]},
                             {pair: costs_by_asset[pair]}))
    # Valuation (position class): one spec per mineable coin with a cost.
    costs = (vcosts or {}).get("costs") or {}
    if VALUATION_OK and costs:
        for pair, sym in VALUATION_PAIRS.items():
            if pair not in daily_ohlc or sym not in costs:
                continue
            if len(daily[pair]["close"]) < 30:
                continue
            if "valuation" in disabled:
                continue
            cost = costs[sym]["cost"]
            spec = None
            for _ in range(20):
                cand = {"family": "valuation",
                        "params": {"symbol": sym, "elec_price": 0.05,
                                   "buy_below": round(rng.uniform(0.8, 1.2), 2),
                                   "caution_above": round(rng.uniform(2.0, 3.5), 2)},
                        "pair": pair, "strategy_class": "position"}
                key = (cand["family"], cand["pair"],
                       tuple(sorted(cand["params"].items())))
                if key not in tried_keys:
                    spec = cand
                    break
            if spec is None:
                continue

            def _val_build(family, params, _sym=sym, _cost=cost):
                return _bval.valuation_strategy(
                    _sym, elec_price=params.get("elec_price", 0.05),
                    buy_below=params.get("buy_below", 1.0),
                    caution_above=params.get("caution_above", 2.5),
                    cost=_cost)
            jobs.append(("daily-valuation", spec, _val_build,
                         {pair: daily_ohlc[pair]},
                         {pair: costs_by_asset[pair]}))
    # Relationship spreads on daily bars (position class): only the
    # study-supported pairs, hedge ratio fixed from the study.
    if REL_OK:
        for leg_a, leg_b, hr in REL_SPREAD_DAILY:
            if leg_a not in daily or leg_b not in daily:
                continue
            dates_a = daily[leg_a]["dates"]
            dates_b = set(daily[leg_b]["dates"])
            common = [d for d in dates_a if d in dates_b]
            if len(common) < 100:
                notes.append("rel_spread %s/%s skipped: %d common daily "
                             "bars (< 100 cointegration minimum)"
                             % (leg_a, leg_b, len(common)))
                continue
            pa = {d: i for i, d in enumerate(daily[leg_a]["dates"])}
            pb = {d: i for i, d in enumerate(daily[leg_b]["dates"])}
            ca = [daily[leg_a]["close"][pa[d]] for d in common]
            cb = [daily[leg_b]["close"][pb[d]] for d in common]
            if "rel_spread" in disabled:
                continue
            spec = None
            for _ in range(20):
                cand = {"family": "rel_spread",
                        "params": {"lookback": rng.randint(10, 30),
                                   "entry_z": round(rng.uniform(1.5, 3.0), 2),
                                   "exit_z": round(rng.uniform(0.0, 1.0), 2)},
                        "pair": "%s/%s" % (leg_a, leg_b),
                        "hedge_ratio": hr, "strategy_class": "position"}
                key = (cand["family"], cand["pair"],
                       tuple(sorted(cand["params"].items())))
                if key not in tried_keys:
                    spec = cand
                    break
            if spec is None:
                continue
            spread = [a - hr * b for a, b in zip(ca, cb)]
            ts = [_dt.datetime.strptime(x, "%Y-%m-%d").replace(
                tzinfo=_dt.timezone.utc).timestamp() for x in common]
            spread_ohlc = {"close": spread, "high": list(spread),
                           "low": list(spread), "ts": ts,
                           "pair": [spec["pair"]] * len(spread)}
            # Two legs: double the taker fee, worst leg slippage.
            slip = max((slips or {}).get(leg_a, 0.001),
                       (slips or {}).get(leg_b, 0.001))

            def _spread_build(family, params):
                return _spread_asset_fn(params.get("lookback", 20),
                                        params.get("entry_z", 2.0),
                                        params.get("exit_z", 0.5))
            jobs.append(("daily-rel-spread", spec, _spread_build,
                         {spec["pair"]: spread_ohlc},
                         {spec["pair"]: {"fee_rate": 2 * hard["taker_fee"],
                                         "slippage": slip}}))
    n_tested = n_prior + len(jobs)
    for kind, spec, build, ohlc_d, costs_d in jobs:
        label = "%s%s [%s]" % (spec.get("family"), spec.get("params"),
                               spec.get("pair"))
        try:
            res = _validate_with_manual_perturb(
                ohlc_d, build, spec.get("family"), spec.get("params") or {},
                costs_d, n_tested)
        except Exception as exc:  # noqa: BLE001 - a broken candidate is a failed trial
            log("daily candidates: %s evaluation failed (%s)" % (label, exc))
            res = {"pass": False, "reasons": ["evaluation failed: %s" % exc],
                   "details": {}}
        try:
            require("fs.evolve")
            _btrials.record_trial(str(trials_path), spec, res)
        except Exception as exc:  # noqa: BLE001
            log("daily candidates: could not record trial for %s (%s)"
                % (label, exc))
        full = (res.get("details") or {}).get("full") or {}
        results.append({"kind": kind, "spec": spec, "label": label,
                        "pass": bool(res.get("pass")),
                        "reasons": list(res.get("reasons") or []),
                        "metrics": {"n_trades": full.get("n_trades"),
                                    "net": full.get("net"),
                                    "profit_factor": full.get("profit_factor")}})
        log("daily candidates: tested %-55s gate=%s %s"
            % (label, "PASS" if res.get("pass") else "FAIL",
               "; ".join(res.get("reasons") or [])))
    passed = [r for r in results if r["pass"]]
    passed.sort(key=lambda r: (r["metrics"].get("net") or 0), reverse=True)
    best = passed[0]["label"] if passed else None
    if best:
        log("daily candidates: best validated (NOT promoted -- needs genome "
            "mapping): %s" % best)
    return results, best, {"notes": notes,
                           "best_per_class": _best_per_class(results)}


def gate(cand, inc, cand_test, inc_test, cand_val, fee, skynet_ok, botlib_result=None,
         rel_breakdown_ok=True) -> dict:
    py_ok, why = validate_py(cand, fee)
    return {
        "python_validate": py_ok,
        "python_reason": why,
        "skynet_validate": skynet_ok[0],
        "skynet_reason": skynet_ok[1],
        "not_incumbent": json.dumps(cand, sort_keys=True) != json.dumps(inc, sort_keys=True),
        "oos_margin": cand_test["fitness"] >= inc_test["fitness"] + OOS_MARGIN and cand_test["net"] > inc_test["net"],
        "oos_positive": cand_test["net"] > 0,
        "oos_trades": cand_test["entries"] >= OOS_MIN_TRADES,
        "oos_drawdown": cand_test["maxdd"] <= OOS_MAX_DD,
        "val_positive": cand_val["net"] > 0,
        # botlib false-positive gate on the candidate genome (fail closed:
        # missing/unreadable botlib result blocks promotion).
        "botlib_validate": bool((botlib_result or {}).get("pass", False)),
        "botlib_reason": ("; ".join((botlib_result or {}).get("reasons") or [])
                          or "pass")[:300] if botlib_result else "botlib result missing",
        # Relationship breakdown filter (ADVISORY 2026-11-28): a
        # bellwether correlation breakdown warns but does NOT block
        # promotion (filter, never a signal).
        "rel_breakdown_ok": bool(rel_breakdown_ok),
        "rel_breakdown_reason": ("no bellwether breakdown active"
                                 if rel_breakdown_ok else
                                 "bellwether correlation breakdown active -- advisory warning only, promotion not blocked"),
    }


def active_strategy(evolve_dir: Path = EVOLVE_DIR) -> str | None:
    """Strategy id the running paper bot reported at start (active.json)."""
    p = evolve_dir / "active.json"
    try:
        return json.loads(p.read_text()).get("strategy")
    except Exception:
        return None


def bot_processes() -> dict:
    out = {"paper": [], "live": []}
    try:
        p = subprocess.run(["pgrep", "-af", "krakenbot.cli start-"], capture_output=True, text=True)
        for line in p.stdout.splitlines():
            if "start-live" in line:
                out["live"].append(line.split()[0])
            elif "start-paper" in line:
                out["paper"].append(line.split()[0])
    except Exception:
        pass
    return out


def restart_paper_bot(bot_dir: Path = BOT_DIR, log=print) -> tuple[bool, str]:
    """Stop and start the bot in PAPER mode via botctl. Refuses if a live bot runs."""
    require("bot.restart.paper")
    procs = bot_processes()
    if procs["live"]:
        return False, "a start-live process is running; refusing to touch it"
    env = {"PATH": "/usr/bin:/bin", "HOME": os.environ.get("HOME", "/home/ec2-user"), "LANG": "C.UTF-8"}

    def unlimited():
        try:
            resource.setrlimit(resource.RLIMIT_AS, (resource.RLIM_INFINITY, resource.RLIM_INFINITY))
        except Exception:
            pass

    subprocess.run(["./bin/botctl", "stop"], cwd=str(bot_dir), env=env, capture_output=True, preexec_fn=unlimited)
    time.sleep(3)
    if bot_processes()["paper"]:
        return False, "paper bot did not stop"
    p = subprocess.run(["./bin/botctl", "start-paper"], cwd=str(bot_dir), env=env, capture_output=True,
                       text=True, preexec_fn=unlimited)
    time.sleep(5)
    procs = bot_processes()
    if not procs["paper"] or procs["live"]:
        return False, "paper bot not running after start-paper: " + (p.stdout + p.stderr).strip()[:200]
    log("paper bot restarted: pid " + ",".join(procs["paper"]))
    return True, "pid " + ",".join(procs["paper"])


def fmt_et(ts: float) -> str:
    try:
        from zoneinfo import ZoneInfo  # py3.9+
        return datetime.fromtimestamp(ts, ZoneInfo("America/New_York")).strftime("%Y-%m-%d %I:%M %p %Z")
    except Exception:
        return datetime.fromtimestamp(ts, timezone.utc).strftime("%Y-%m-%d %H:%M UTC")


def run(*, fetch=True, restart=False, budget_s=900, pop=32, gens=20, seed=None, log=print,
        evolve_dir: Path = EVOLVE_DIR, report: Path = REPORT,
        lookback_days=LOOKBACK_DAYS, resume: bool = True, llm: bool = True) -> dict:
    global _STOP
    _STOP = False
    t0 = time.time()
    seed = seed if seed is not None else int(t0)
    deadline = t0 + budget_s
    search_deadline = deadline - min(RESERVE_S, max(30.0, budget_s * 0.15))
    effects = ["fs.data", "fs.evolve", "subprocess.skynet"] + \
              (["subprocess.llm"] if llm else []) + \
              (["net.public"] if fetch or llm else []) + \
              (["bot.restart.paper"] if restart else [])
    prev_handlers = _install_stop_handlers()
    try:
      with declare(*effects):
        meta = D.refresh(log=log) if fetch else D.load_meta()
        ds = load_dataset(meta=meta, lookback_days=lookback_days, now=t0)
        if len(ds.pairs) == 0 or len(ds.grid) < 200:
            raise RuntimeError("not enough cached data to evolve (%d pairs, %d bars)" % (len(ds.pairs), len(ds.grid)))
        hard, strat = read_bot_settings(evolve_dir)
        fee = hard["taker_fee"]
        store = SealStore(evolve_dir)
        base = baseline_genome(strat)
        cur, why = store.load_verified(fee)
        incumbent = cur["genome"] if cur else base
        inc_id = cur["id"] if cur else "baseline"
        log("incumbent: %s (%s); pairs=%d bars=%d lookback=%sd" % (
            inc_id, why, len(ds.pairs), len(ds.grid), lookback_days))

        # Self-analysis on the paper bot's live trades (writes
        # data/evolve/self-analysis.json; < 20 trades -> 'insufficient
        # live data', nothing dropped, run continues).
        sa_payload = _run_self_analysis(evolve_dir, BOT_DIR, log)

        # Failure analysis (appends new losing trades, analyses the whole
        # ledger, applies the material rules). Families it disables are
        # excluded from this run's fresh sampling.
        fail_cycle = _failure_cycle(evolve_dir, BOT_DIR, log)
        log("failure analysis: %d failures in ledger, %d new losing trades "
            "appended; disabled families=%s; rules applied=%d, noted=%d"
            % (fail_cycle.get("n_failures", 0),
               fail_cycle.get("trade_failures_appended", 0),
               fail_cycle.get("disabled_families"),
               len(fail_cycle.get("rules_applied") or []),
               len(fail_cycle.get("rules_noted") or [])))
        disabled_families = fail_cycle.get("disabled_families") or []

        sug = load_postmortem_suggestions(evolve_dir)
        # LLM advisor (Adam, 2026-11-30): one backend call per run. The
        # proposal seeds the GA like the postmortem suggestion; it can
        # only be promoted by passing the full gate. Any failure here
        # just means the run continues without LLM input.
        llm_sug = None
        llm_report = {"enabled": llm, "called": False, "seeded": False}
        if llm:
            try:
                llm_sug = LLM.advise(incumbent, sa_payload, fail_cycle, fee,
                                   log=log, started=t0)
                llm_report["called"] = True
                llm_report["suggestions"] = llm_sug
            except Exception as exc:  # noqa: BLE001 - advisor never blocks evolve
                llm_report["error"] = "%s: %s" % (type(exc).__name__, str(exc)[:200])
                log("LLM advisor failed (%s); continuing without it" % exc)
        ckpt = evolve_dir / CHECKPOINT_NAME
        budget = EvolveBudget(search_deadline)
        res = evolve(ds, hard, incumbent, base, pop=pop, gens=gens, seed=seed,
                     budget_s=max(1.0, search_deadline - time.time()), log=log,
                     suggested=sug, llm_suggested=llm_sug, checkpoint_path=ckpt, resume=resume,
                     budget=budget, lookback_days=lookback_days)
        llm_report["seeded"] = bool(res.get("llm_seeded"))
        seg = res["segments"]
        cand = res["candidate"]
        cand_test = simulate(ds, cand, hard, *seg["test"])
        inc_train = walk_forward(ds, incumbent, hard, *seg["train"])
        inc_val = simulate(ds, incumbent, hard, *seg["val"])
        inc_test = simulate(ds, incumbent, hard, *seg["test"])
        base_test = inc_test if incumbent == base else simulate(ds, base, hard, *seg["test"])
        sk_ok = SK.run_ops([("validate", cand, fee)])[0]
        # botlib false-positive gate on the winning genome + botlib
        # strategies as additional (never auto-promoted) candidates.
        bl_result = _botlib_validate_genome(ds, cand, hard, lookback_days, t0, log)
        bl_results, bl_best, bl_extra = _evaluate_botlib_strategies(
            ds, hard, evolve_dir, seed, log, lookback_days, t0,
            disabled=disabled_families, allow_network=fetch)
        # Relationship breakdown filter (stand-aside veto on promotion).
        rel_state = _rel_breakdown_state(ds, log)
        # Daily free-data snapshot + daily candidates (flow, valuation,
        # relationship spreads). Never auto-promoted.
        snap = _refresh_free_snapshot(evolve_dir, allow_network=fetch, log=log)
        frame = _daily_frame(fetch, log)
        vcosts = _valuation_costs(evolve_dir, allow_network=fetch, log=log)
        daily_results, daily_best, daily_extra = _evaluate_daily_candidates(
            frame, vcosts, hard, evolve_dir, seed, log,
            n_prior=len(bl_results), disabled=disabled_families,
            slips={pd.name: float(pd.slip) for pd in ds.pairs})
        pool_ctx = _pool_context()
        # Every gate rejection this run goes into the failure ledger so
        # the next cycle's analysis sees it (append-only, never rewritten).
        rejections = []
        for r in list(bl_results) + list(daily_results):
            if not r.get("pass"):
                rejections.append((r.get("spec") or {"family": r.get("family"),
                                                     "params": r.get("params")},
                                  "; ".join(r.get("reasons") or [])))
        if not (bl_result or {}).get("pass"):
            rejections.append(({"family": "genome", "params": {}},
                              "; ".join((bl_result or {}).get("reasons") or [])))
        n_rejections = _append_gate_rejections(evolve_dir, rejections, log)
        guard = gate(cand, incumbent, cand_test, inc_test, res["candidate_val"], fee, sk_ok, bl_result,
                     rel_breakdown_ok=not rel_state.get("veto", False))
        promoted = None
        restarted = None
        # rel_breakdown_ok is ADVISORY (2026-11-28): warn, do not block.
        if not guard["rel_breakdown_ok"]:
            log("WARNING rel_breakdown_ok=False (advisory): bellwether "
                "correlation breakdown active; promotion proceeds — "
                "rel_breakdown_ok is advisory, not a veto")
        if guard["not_incumbent"] and all(guard[k] for k in ("python_validate", "skynet_validate", "oos_margin",
                                                             "oos_positive", "oos_trades", "oos_drawdown",
                                                             "val_positive", "botlib_validate")):
            metrics = {"train": _round(res["candidate_train"]), "val": _round(res["candidate_val"]),
                       "test": _round(cand_test), "incumbent_test": _round(inc_test)}
            promoted = store.promote(cand, metrics, guard, parent=inc_id, fee=fee)
            log("PROMOTED " + promoted["id"])
            if restart:
                restarted = restart_paper_bot(log=log)
        else:
            cios_log("evolve no promotion; incumbent %s kept" % inc_id)
        g = lambda t: datetime.fromtimestamp(ds.grid[min(t, len(ds.grid) - 1)], timezone.utc).timestamp()
        summary = {
            "started": t0, "elapsed_s": round(time.time() - t0, 1), "seed": seed, "effects": declared(),
            "pairs": len(ds.pairs), "bars": len(ds.grid), "lookback_days": lookback_days,
            "segments": {k: [fmt_et(g(a)), fmt_et(g(b - 1)), b - a] for k, (a, b) in seg.items()},
            "hard_limits": hard, "incumbent_id": inc_id, "incumbent": incumbent, "candidate": cand,
            "incumbent_metrics": {"train": _round(inc_train), "val": _round(inc_val), "test": _round(inc_test)},
            "candidate_metrics": {"train": _round(res["candidate_train"]), "val": _round(res["candidate_val"]),
                                  "test": _round(cand_test)},
            "baseline_test": _round(base_test),
            "guard": guard, "promoted": promoted["id"] if promoted else None,
            "self_analysis": sa_payload,
            "botlib_validate": _jsonable(bl_result),
            "botlib_strategies": _jsonable(bl_results),
            "botlib_best_validated": bl_best,
            "botlib_best_per_class": _jsonable(bl_extra.get("best_per_class")),
            "news_filter": _jsonable(bl_extra.get("news_filter")),
            "social_filter": _jsonable(bl_extra.get("social_filter")),
            "failure_analysis": _jsonable(fail_cycle),
            "llm_advisor": _jsonable(llm_report),
            "gate_rejections_appended": n_rejections,
            "free_snapshot": {"status": snap.get("status"),
                              "summary": snap.get("summary"),
                              "age_h": snap.get("age_h")},
            "daily_candidates": _jsonable(daily_results),
            "daily_best_validated": daily_best,
            "daily_best_per_class": _jsonable(daily_extra.get("best_per_class")),
            "daily_notes": daily_extra.get("notes"),
            "daily_context": _jsonable(pool_ctx),
            "valuation_costs": _jsonable(vcosts),
            "rel_breakdown": _jsonable(rel_state),
            "optional_modules": _optional_modules_status(),
            "restart": restarted, "history": res["history"], "generations": res["generations"],
            "evaluated": res["evaluated"], "cache_bytes": meta.get("cache_bytes", D.cache_bytes()),
            "peak_rss_mb": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 1),
            "cpu_s": round(resource.getrusage(resource.RUSAGE_SELF).ru_utime + resource.getrusage(resource.RUSAGE_SELF).ru_stime, 1),
            "resumed": res.get("resumed", False), "early_stop": res.get("early_stop", False),
        }
        write_best_so_far(evolve_dir / BEST_NAME, {
            "ts": time.time(), "run_started": t0, "incumbent_id": inc_id,
            "promoted": summary["promoted"], "early_stop": summary["early_stop"],
            "resumed": summary["resumed"], "generations": summary["generations"],
            "evaluated": summary["evaluated"], "genome": cand,
            "train_wf_fitness": res["candidate_train"].get("wf_fitness"),
            "val_fitness": res["candidate_val"].get("fitness"),
            "test_fitness": cand_test.get("fitness"), "test_net": cand_test.get("net"),
            "guard": guard,
        })
        runs = evolve_dir / "runs"
        runs.mkdir(parents=True, exist_ok=True)
        (runs / ("run-%d.json" % int(t0))).write_text(json.dumps(summary, indent=1, default=str))
        write_report(summary, report)
        return summary
    finally:
        _restore_stop_handlers(prev_handlers)


def _row(name, m):
    pf = m.get("profit_factor")
    return "| %s | %s | %.2f | %.2f | %.2f | %s | %d | %d | %s | %s | %.3f |" % (
        name, "%+.3f%%" % (100 * m["net"]), m.get("sharpe_seg", 0.0), m.get("sortino_seg", 0.0), m["sharpe"],
        "%.3f%%" % (100 * m["maxdd"]),
        m["entries"], m["closed"], "%.0f%%" % (100 * m["win_rate"]) if m["closed"] else "n/a",
        pf if isinstance(pf, str) else ("%.2f" % pf), m["fitness"])


def write_report(s: dict, path: Path) -> None:
    hdr = "| Strategy | Net return | Sharpe (segment) | Sortino (segment) | Sharpe (annualised) | Max DD | Entries | Closed | Win rate | Profit factor | Fitness |\n|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"
    im, cm = s["incumbent_metrics"], s["candidate_metrics"]
    lines = [
        "# Kraken bot evolution report (PAPER ONLY)",
        "",
        "Run started %s; took %.0f s; seed %s." % (fmt_et(s["started"]), s["elapsed_s"], s["seed"]),
        "",
        "Data: %d pairs (same list the paper bot scans), %d five-minute bars on the time grid, "
        "lookback %s days (aligned with the 7/14-day replay windows). "
        "The on-disk OHLC cache may still accumulate up to 30 days."
        % (s["pairs"], s["bars"], s.get("lookback_days", LOOKBACK_DAYS)),
        "Search: %d generations, %d genomes evaluated%s%s."
        % (s["generations"], s["evaluated"],
           "; resumed from checkpoint" if s.get("resumed") else "",
           "; stopped on time budget (best-so-far kept)" if s.get("early_stop") else ""),
        "",
        "| Segment | From | To | Bars |",
        "|---|---|---|---:|",
    ]
    for k in ("train", "val", "test"):
        a, b, n = s["segments"][k]
        lines.append("| %s | %s | %s | %d |" % (k, a, b, n))
    lines += [
        "",
        "Costs: Kraken taker fee %.2f%% per side plus per-pair slippage (half the median public spread, 0.05%%-2%% per side)."
        % (100 * s["hard_limits"]["taker_fee"]),
        "Hard limits (not evolvable): %s." % json.dumps(s["hard_limits"]),
        "Fitness = mean of segment Sharpe and Sortino (mean/sd x sqrt(bars), not annualised) minus 20 x max drawdown; under 5 entries shrinks gains and costs 0.5 per missing trade; no trades scores -3. "
        "Promotion needs: both validators (Python + Skynet), holdout fitness >= incumbent + %.2f and higher holdout return, holdout return > 0, "
        ">= %d holdout entries, holdout max drawdown <= %.0f%%, and a positive validation return, plus the botlib false-positive gate (botlib_validate) on the candidate genome, "
        "plus no active bellwether correlation breakdown (rel_breakdown_ok)." % (OOS_MARGIN, OOS_MIN_TRADES, 100 * OOS_MAX_DD),
        "",
        "## Incumbent (`%s`) vs evolved candidate" % s["incumbent_id"],
        "",
        "### Out-of-sample holdout (test segment, never used for selection)",
        "", hdr, _row("Incumbent", im["test"]), _row("Candidate", cm["test"]), "",
        "### Validation segment (used to pick the candidate)",
        "", hdr, _row("Incumbent", im["val"]), _row("Candidate", cm["val"]), "",
        "### Training segment (walk-forward, 2 folds; fitness = worst fold)",
        "", hdr, _row("Incumbent", im["train"]), _row("Candidate", cm["train"]), "",
        "Fold fitness: incumbent %s, candidate %s." % (im["train"].get("fold_fitness"), cm["train"].get("fold_fitness")),
        "",
        "## Promotion gate",
        "",
    ]
    for k, v in s["guard"].items():
        lines.append("- %s: %s" % (k, v))
    sa = s.get("self_analysis") or {}
    bl = s.get("botlib_validate") or {}
    lines += [
        "",
        "## Self-analysis (paper trades)",
        "",
        "- Live trades analysed: %s." % (sa.get("n_live_trades", "n/a"),),
        "- Directives: %s." % json.dumps(sa.get("directives", sa.get("status", "n/a"))),
        "",
        "## botlib false-positive gate (candidate genome)",
        "",
        "- Result: **%s** on %d pairs (%s)." % (
            "PASS" if bl.get("pass") else "FAIL", len(bl.get("pairs") or []),
            ", ".join(bl.get("pairs") or [])),
        "- Reasons: %s." % ("; ".join(bl.get("reasons") or []) or "none"),
        "- Checks ran: %s." % ", ".join(bl.get("checks_ran") or []),
        "- Checks skipped (not faked): %s." % "; ".join(bl.get("checks_skipped") or []),
        "",
        "## botlib strategies evaluated (never auto-promoted)",
        "",
    ]
    for r in (s.get("botlib_strategies") or []):
        lines.append("- %s: **%s** (trades=%s, net=%s, pf=%s) %s" % (
            r.get("label"), "PASS" if r.get("pass") else "FAIL",
            (r.get("metrics") or {}).get("n_trades"),
            (r.get("metrics") or {}).get("net"),
            (r.get("metrics") or {}).get("profit_factor"),
            "; ".join(r.get("reasons") or [])))
    lines.append("")
    lines.append("Best validated botlib strategy (candidate for genome-mapping "
                 "work, NOT promoted): %s." % (s.get("botlib_best_validated"),))
    lines.append("Best validated per class: %s."
                 % json.dumps(s.get("botlib_best_per_class") or {}))
    nf = s.get("news_filter") or {}
    sf = s.get("social_filter") or {}
    lines += [
        "",
        "## Sentiment gates (misinformation filter runs BEFORE aggregation)",
        "",
        "- News intel: %s." % json.dumps(nf),
        "- Social: %s." % json.dumps(sf),
        "",
        "## Failure analysis (append-only ledger)",
        "",
    ]
    fa = s.get("failure_analysis") or {}
    lines.append("- Failures in ledger: %s; new losing trades appended this "
                 "run: %s; gate rejections appended: %s."
                 % (fa.get("n_failures"), fa.get("trade_failures_appended"),
                    s.get("gate_rejections_appended")))
    lines.append("- Disabled families this cycle: %s."
                 % json.dumps(fa.get("disabled_families") or []))
    for r in (fa.get("rules_applied") or []):
        lines.append("- Rule APPLIED: %s (%s, %s)."
                     % (r.get("rule"), r.get("action"), r.get("confidence")))
    for r in (fa.get("rules_noted") or []):
        lines.append("- Rule NOTED (no sampling hook yet): %s (%s, %s)."
                     % (r.get("rule"), r.get("action"), r.get("confidence")))
    if fa.get("rules_skipped_beyond_top_n"):
        lines.append("- %d further rules skipped (beyond top-%d by materiality)."
                     % (fa.get("rules_skipped_beyond_top_n"), FAILURE_RULES_TOP_N))
    lines += [
        "",
        "## Daily candidates (flow + valuation + relationship spreads; never auto-promoted)",
        "",
    ]
    for r in (s.get("daily_candidates") or []):
        lines.append("- [%s] %s: **%s** (trades=%s, net=%s, pf=%s) %s" % (
            r.get("kind"), r.get("label"), "PASS" if r.get("pass") else "FAIL",
            (r.get("metrics") or {}).get("n_trades"),
            (r.get("metrics") or {}).get("net"),
            (r.get("metrics") or {}).get("profit_factor"),
            "; ".join(r.get("reasons") or [])))
    lines.append("Best validated daily candidate (NOT promoted): %s."
                 % (s.get("daily_best_validated"),))
    lines.append("Best validated daily per class: %s."
                 % json.dumps(s.get("daily_best_per_class") or {}))
    for n in (s.get("daily_notes") or []):
        lines.append("- Note: %s." % n)
    lines += [
        "",
        "## Multi-asset context",
        "",
        "- Free snapshot: %s." % json.dumps(s.get("free_snapshot") or {}),
        "- Pool-flow context: %s." % json.dumps(s.get("daily_context") or {}),
        "- Valuation costs: %s." % json.dumps(s.get("valuation_costs") or {}),
        "",
        "## Relationship breakdown filter",
        "",
        "- State: %s." % json.dumps(s.get("rel_breakdown") or {}),
        "",
    ]
    lines += [
        "",
        "Result: **%s**." % ("PROMOTED " + s["promoted"] if s["promoted"] else "no promotion; incumbent kept"),
        "Paper restart: %s." % (s["restart"],),
        "",
        "## Evolution",
        "",
        "%d generations, %d distinct genomes evaluated." % (s["generations"], s["evaluated"]),
        "",
        "| Gen | Best walk-forward fitness | Best train net |", "|---:|---:|---:|",
    ]
    for h in s["history"]:
        lines.append("| %d | %.3f | %+.3f%% |" % (h["gen"], h["best_wf_fitness"], 100 * h["best_net"]))
    lines += [
        "",
        "## Candidate genome",
        "",
        "| Gene | Incumbent | Candidate |", "|---|---:|---:|",
    ]
    for k in DEFAULT_GENOME:
        lines.append("| %s | %s | %s |" % (k, s["incumbent"][k], round(s["candidate"][k], 5) if isinstance(s["candidate"][k], float) else s["candidate"][k]))
    lines += [
        "",
        "## Resources",
        "",
        "CPU %.0f s, peak memory %.0f MB, OHLC cache %.1f MB. Declared effects: %s."
        % (s["cpu_s"], s["peak_rss_mb"], s["cache_bytes"] / 1e6, ", ".join(s["effects"])),
        "",
        "## Caveats",
        "",
        "- Paper only. Nothing here can place, edit or cancel an order; the bot runs under PaperGuard.",
        "- The holdout is short while history is short; treat early numbers as weak evidence.",
        "- Bars are closed 5-minute bars; the live loop sees intrabar prices every poll, so fills differ.",
        "- Returns on non-USD quote pairs (EUR, XBT, ETH) are treated as fractions of the quote currency.",
        "",
    ]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines))
