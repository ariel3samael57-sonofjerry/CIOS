"""Forex evolve loop (7x/day: 00:25, 06:25, 09:25, 12:25, 15:25, 18:25, 21:25 ET; Kraken parity, Adam 2026-12-01, staggered +10m off Kraken :15 per conflict audit).

Parity with the Kraken evolve loop. Each run:

1. Self-analysis on the paper trades (botlib.self_analysis) -> written to
   state/self-analysis.json; its directives drop losing strategies and
   focus sampling on families that work live.
2. Fresh candidates from botlib.strategies.sample_candidates (seeded per
   run, excluding everything already in the trials record) -- at least 6
   candidates spanning at least 3 families, including at least one
   composite and, when sentiment data exists, one news-based candidate.
3. Every candidate is backtested with the botlib backtester on the recent
   H4 window for the 7 majors and run through botlib.validate_strategy()
   (the 5-check false-positive gate). Any candidate that fails the gate
   is REJECTED, even if its raw backtest looks great.
4. Every candidate trial is recorded (state/trials.jsonl) so the loop
   learns from failures and never repeats dead ends.
5. Promotion (paper only, into state/strategy.json): the best
   VALIDATED candidate must beat the current config by >25% net pips AND
   have profit factor > 1.2. strategy.json now holds any OHLC-computable
   family (strategy_family / strategy_params / strategy_components,
   extended 2026-11-28); news/flow families are NOT promotable (the
   paper loop has no live external data at trade time) and are recorded
   as promotion_blocked instead.

KEEP-TRYING RULE (Adam's order, 2026-11-28): the validation gate is a
filter, NOT a stopping condition. If nothing passes, the run still ends
having tested fresh candidates and recorded the trials -- the next run
generates new ones. There is no give-up state. The loop never stalls,
stops, or sits idle because the gate rejected everything.

Uses the paper loop's candle cache when the OANDA API is down; exits
gracefully with no promotion if there is no usable data.

Paper only. Never live trading, never real money.
"""

import json
import os
import random
import sys
import time
from collections import Counter
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
# botlib lives at /root/cios/botlib (parent of this forexbot/ dir).
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from paper_guard import PaperGuard
from oanda_client import OandaReadOnlyClient
import strategy as strat

try:
    from botlib.backtest import backtest as _bt_backtest
    from botlib import self_analysis as _sa
    from botlib import strategies as _strats
    from botlib import trials as _trials
    from botlib import validate as _val
    BOTLIB_OK = True
    BOTLIB_ERROR = None
except Exception as e:  # noqa: BLE001 - evolve must degrade gracefully
    _bt_backtest = _sa = _strats = _trials = _val = None
    BOTLIB_OK = False
    BOTLIB_ERROR = '%s: %s' % (type(e).__name__, e)

# LLM backend (botlib.model_call -> cios-model quota chain). Import-guarded;
# if it is missing the LLM advisor is disabled and the run continues.
try:
    from botlib import model_call as _model
    MODEL_OK = True
except Exception:  # noqa: BLE001
    _model = None
    MODEL_OK = False

# News-sentiment wiring (import-guarded; degrades to flat when absent).
try:
    from botlib import news_strategy as _news
    from botlib import sentiment as _sentiment
    NEWS_OK = True
except Exception:  # noqa: BLE001
    _news = _sentiment = None
    NEWS_OK = False

# Cross-market flows (import-guarded). Registered into the shared REGISTRY
# so make_strategy("flow_momentum"/"flow_leader") works. NOTE: flow
# strategies are evaluated on DAILY bars (their flow series are daily);
# they are never sampled for the H4 pool (see the pool filter in main).
try:
    from botlib import flows as _bflows
    FLOWS_OK = bool(BOTLIB_OK)
    if FLOWS_OK:
        _bflows.register_flow_strategies(_strats.REGISTRY)
except Exception:  # noqa: BLE001
    _bflows = None
    FLOWS_OK = False

# Free data sources (import-guarded; daily snapshot, no signup anywhere).
# Standing rule: free APIs needing a signup are NEVER auto-registered.
try:
    from botlib import datasources as _dsrc
    from botlib import scrapers as _scrapers
    DATASOURCES_OK = True
except Exception:  # noqa: BLE001
    _dsrc = _scrapers = None
    DATASOURCES_OK = False

# Failure analysis + strategy classes (import-guarded). Ledger is
# append-only JSONL (state/failures.jsonl); each cycle appends new
# losing trades + gate rejections, analyses the whole ledger, and
# applies the material rules (see _failure_cycle).
try:
    from botlib import failure_analysis as _bfail
    FAILURE_OK = True
except Exception:  # noqa: BLE001
    _bfail = None
    FAILURE_OK = False

# Relationship study (import-guarded; registered only). NO relationship
# candidates for forex: rel_lead_lag has no supported parameters (the
# study found no lead-lag anywhere), rel_spread needs a supported pair
# (none exists for FX -- dollar->commodities and pair->pair lead-lag
# are unanswered until forex candles exist), and rel_corr_breakdown
# needs a supported pair to filter on. Registration keeps the hook.
try:
    from botlib import relationships as _brel
    REL_OK = bool(BOTLIB_OK)
    if REL_OK:
        _brel.register_relationship_strategies(_strats.REGISTRY)
except Exception:  # noqa: BLE001
    _brel = None
    REL_OK = False

# Misinformation gate (import-guarded). CRITICAL: every news sentiment
# signal passes through filter_verified_sentiment() BEFORE aggregation
# (see _load_sentiment_by_pair) -- a signal built on false information
# must never reach the framework. Social candidates are NOT wired for
# forex: StockTwits symbols are crypto-only (BTC/ETH/SOL/XRP/DOGE), so
# no social source covers a currency pair.
try:
    from botlib import misinformation as _bmisinfo
    SOCIAL_OK = True
except Exception:  # noqa: BLE001
    _bmisinfo = None
    SOCIAL_OK = False

# Valuation is NOT wired here: no mineable FX exists (see run log).

# --- WIRING STATUS -------------------------------------------------------
# ALL modules are now COMPLETE (nothing pending): core botlib, news
# sentiment (H4 candidates, flat when the dormant intel pipeline has no
# data), flows (daily EUR_USD flow-leader candidate), datasources /
# scrapers (daily free-data snapshot), failure-analysis + strategy
# classes (ledger + per-cycle rules + per-class sampling), relationship
# study (registered; no FX candidates -- see above), social +
# misinformation (misinformation gate on the news path; no social
# candidates -- StockTwits is crypto-only). Valuation: not applicable
# to forex (no mineable FX) -- not wired, by design.
def _optional_modules_status():
    status = {}
    for name in ('flows', 'datasources', 'scrapers', 'failure_analysis',
                 'relationships', 'misinformation'):
        try:
            __import__('botlib.' + name)
            status[name] = 'present + wired'
        except Exception:  # noqa: BLE001
            status[name] = 'pending (module not present)'
    status['valuation'] = ('not applicable to forex (no mineable FX) -- '
                           'not wired, by design')
    status['relationships-note'] = ('registered only; no FX candidates -- '
                                    'no lead-lag found, no supported FX pair')
    status['social-note'] = ('misinformation gate wired on the news path; '
                             'no social candidates -- StockTwits is crypto-only')
    return status
# -------------------------------------------------------------------------

BASE = os.path.dirname(os.path.abspath(__file__))
STATE = os.path.join(BASE, 'state')
STRATEGY_PATH = os.path.join(STATE, 'strategy.json')
CACHE = os.path.join(STATE, 'candles-cache.json')
EVOLVE_PATH = os.path.join(STATE, 'evolve.json')
PAPER_STATE = os.path.join(STATE, 'paper-state.json')
PAPER_TRADES_LOG = os.path.join(STATE, 'paper-trades.jsonl')
SELF_ANALYSIS_PATH = os.path.join(STATE, 'self-analysis.json')
TRIALS_PATH = os.path.join(STATE, 'trials.jsonl')
FAILURE_LEDGER_PATH = os.path.join(STATE, 'failures.jsonl')
FLAGGED_PATH = os.path.join(STATE, 'flagged-sentiment.jsonl')
FAILURE_RULES_TOP_N = 5  # apply at most this many failure rules per cycle

CARRY_FEED_PATH = os.path.join(STATE, "carry-yield-feed.json")
CARRY_FEED_MAX_AGE_S = 36 * 3600


def load_carry_feed():
    """Staking/LP carry-yield advisory feed (cios.carry-yield-feed v1).

    Written by the Kraken yield scanner (Adam 2026-12-01). ADVISORY
    ONLY: features may inform candidate generation under the existing
    validation gates; never an order path. Stale (>36h), missing, or
    wrong-schema feeds are treated as absent.
    """
    try:
        feed = json.load(open(CARRY_FEED_PATH))
    except Exception:
        return {"status": "absent"}
    if feed.get("schema") != "cios.carry-yield-feed" or feed.get("version") != 1:
        return {"status": "bad_schema"}
    try:
        gen = datetime.fromisoformat(str(feed.get("generated_at")).replace("Z", "+00:00"))
        age_s = (datetime.now(timezone.utc) - gen).total_seconds()
    except Exception:
        return {"status": "bad_timestamp"}
    if age_s > CARRY_FEED_MAX_AGE_S:
        return {"status": "stale", "age_s": int(age_s)}
    feats = feed.get("features") or {}
    return {"status": "ok", "age_s": int(age_s),
            "yield_regime": feats.get("yield_regime"),
            "usd_cash_yield_pct": feats.get("usd_cash_yield_pct"),
            "crypto_risk_premium_pct": feats.get("crypto_risk_premium_pct"),
            "defi_fee_median_pct": feats.get("defi_fee_median_pct"),
            "pairs_context": feed.get("pairs_context") or {}}


SPREAD = 1.5
PROMOTE_MARGIN = 0.25   # must beat current by >25% net pips
PROMOTE_MIN_PF = 1.2    # and profit factor > 1.2
N_CANDIDATES = 6
MIN_FAMILIES = 3


def now_iso():
    return time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())


def pip(pair):
    return 0.01 if pair.endswith('_JPY') else 0.0001


def _load_paper_trades(cfg):
    """Closed paper trades for self-analysis.

    paper-state.json only carries counts, so the trade list comes from
    paper-trades.jsonl (one line per closed trade, written by paper_loop).
    Returns [] when nothing has traded yet.
    """
    trades = []
    if os.path.exists(PAPER_TRADES_LOG):
        try:
            with open(PAPER_TRADES_LOG) as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        r = json.loads(line)
                    except ValueError:
                        continue
                    trades.append({
                        'pair': r.get('pair'),
                        'strategy': cfg.get('name', 'EMA crossover, H4'),
                        'direction': r.get('direction'),
                        'pnl_pips': r.get('pips_net', r.get('pips', 0.0)),
                        'ts': r.get('exit_time'),
                    })
        except OSError:
            pass
    return trades


def run_self_analysis(cfg):
    """Analyse live paper trades; write state/self-analysis.json.

    Returns (report_dict, directives_dict). With < 20 live trades the
    module returns 'insufficient live data' and drops nothing.
    """
    trades = _load_paper_trades(cfg)
    report = _sa.analyze_trades(trades)
    directives = _sa.improvement_directives(report)
    payload = {'at': now_iso(), 'n_live_trades': len(trades),
               'report': report, 'directives': directives}
    with open(SELF_ANALYSIS_PATH, 'w') as f:
        json.dump(payload, f, indent=1)
    return payload


# --- failure analysis ------------------------------------------------------
def _append_trade_failures(cfg):
    """Append new losing paper trades to the failure ledger (deduped).

    Losses are recorded in PIPS (the forex unit); regime is 'unknown'
    until trades carry a regime label. Returns {"appended", "losers_seen"}.
    """
    if not FAILURE_OK:
        return {'status': 'failure_analysis unavailable', 'appended': 0}
    try:
        existing = _bfail.load_failures(FAILURE_LEDGER_PATH)
    except Exception:  # noqa: BLE001
        existing = []
    seen = {(r.get('asset'), r.get('at')) for r in existing
            if r.get('kind') == 'losing_trade'}
    trades = _load_paper_trades(cfg)
    losers = [t for t in trades if (t.get('pnl_pips') or 0.0) < 0]
    appended = 0
    for t in losers:
        key = (t.get('pair'), t.get('ts'))
        if key in seen:
            continue
        trade = {'strategy': cfg.get('name', 'EMA crossover, H4'),
                 'asset': t.get('pair'), 'pnl': float(t['pnl_pips']),
                 'ts': t.get('ts')}
        try:
            _bfail.record_failure(
                FAILURE_LEDGER_PATH,
                _bfail.trade_to_failure(
                    trade, regime='unknown',
                    what_happened='paper exit %s pnl %.1f pips'
                    % (t.get('pair'), trade['pnl'])))
            appended += 1
            seen.add(key)
        except Exception as e:  # noqa: BLE001
            print('evolve: failure ledger: could not append %s (%s)' % (key, e))
    return {'status': 'ok', 'appended': appended, 'losers_seen': len(losers)}


def _append_gate_rejections(rejections):
    """Append gate rejections [(spec, reason), ...] to the ledger."""
    if not FAILURE_OK or not rejections:
        return 0
    n = 0
    for spec, reason in rejections:
        try:
            _bfail.record_failure(
                FAILURE_LEDGER_PATH,
                _bfail.gate_rejection_to_failure(spec, (reason or '')[:300]))
            n += 1
        except Exception as e:  # noqa: BLE001
            print('evolve: failure ledger: could not append gate rejection (%s)' % e)
    return n


def _failure_cycle(cfg):
    """Per-cycle failure analysis: append new losing trades, analyse the
    whole ledger, return material rules + sampling exclusions.

    Rules are emitted in total-loss order, high-confidence first; only
    the top FAILURE_RULES_TOP_N are applied. A high/medium-confidence
    rule targeting a botlib family excludes that family from this
    cycle's fresh sampling. Asset/regime-specific and tighten/retest
    rules have no sampling hook yet: they are logged as noted, never
    silently dropped. Nothing here bypasses the gate.
    """
    appended = _append_trade_failures(cfg)
    if not (FAILURE_OK and BOTLIB_OK):
        return {'status': 'failure_analysis unavailable',
                'disabled_families': [], 'rules_applied': [],
                'rules_noted': [], 'n_failures': 0,
                'trade_failures_appended': appended.get('appended', 0)}
    try:
        failures = _bfail.load_failures(FAILURE_LEDGER_PATH)
        lessons = _bfail.analyze_failures(failures)
        rules = _bfail.decision_rule_changes(lessons)
    except Exception as e:  # noqa: BLE001
        return {'status': 'analysis failed', 'error': str(e)[:200],
                'disabled_families': [], 'rules_applied': [],
                'rules_noted': [], 'n_failures': 0,
                'trade_failures_appended': appended.get('appended', 0)}
    disabled = []
    applied, noted = [], []
    for rule in rules[:FAILURE_RULES_TOP_N]:
        target = rule.get('target') or {}
        strat = target.get('strategy')
        conf = rule.get('confidence')
        if strat and conf in ('high', 'medium') \
                and strat in _strats.REGISTRY:
            if strat not in disabled:
                disabled.append(strat)
            applied.append({'rule': rule['rule'], 'action': rule['action'],
                            'confidence': conf,
                            'effect': 'family excluded from sampling this cycle'})
        else:
            noted.append({'rule': rule['rule'], 'action': rule['action'],
                          'confidence': conf,
                          'note': 'no sampling hook (asset/regime-specific '
                                  'or advisory); logged, not applied'})
    return {'status': 'ok', 'n_failures': len(failures),
            'trade_failures_appended': appended.get('appended', 0),
            'disabled_families': disabled, 'rules_applied': applied,
            'rules_noted': noted, 'rules_total': len(rules),
            'rules_skipped_beyond_top_n': max(0, len(rules) - FAILURE_RULES_TOP_N),
            'lessons_notes': lessons.get('notes')}


def _best_per_class(results):
    """Best validated candidate per strategy class (compare within class)."""
    best = {}
    for r in results:
        if not r.get('validation_pass'):
            continue
        spec = r.get('spec') or {}
        cls = spec.get('strategy_class')
        if not cls:
            fam = spec.get('family')
            try:
                tags = _strats.classes_of_strategy(fam) if fam else []
            except Exception:  # noqa: BLE001
                tags = []
            cls = tags[0] if tags else 'unclassed'
        net = (r.get('metrics') or {}).get('pips_net')
        if net is None:
            continue
        cur = best.get(cls)
        if cur is None or net > cur['net']:
            best[cls] = {'label': r.get('label'), 'net': net,
                         'profit_factor': (r.get('metrics') or {}).get('profit_factor'),
                         'trades': (r.get('metrics') or {}).get('trades')}
    return best


def _build_strategy_fn(spec, sentiment_by_pair):
    """Build a botlib strategy callable from a candidate spec dict."""
    family = spec.get('family')
    if family == 'composite':
        components = []
        for c in spec.get('components', []):
            components.append((_strats.make_strategy(c['family'], **c['params']),
                               c.get('weight', 1.0)))
        return _strats.composite_strategy('composite', components)
    if family == 'news_sentiment':
        # One callable serving every pair: the ohlc dicts carry a 'pair'
        # list (one entry per bar) so the right sentiment series is used.
        threshold = (spec.get('params') or {}).get('threshold', 0.2)

        def news_fn(ohlc, _series=sentiment_by_pair, _thr=threshold):
            pair = None
            try:
                pair = (ohlc.get('pair') or [None])[0]
            except Exception:  # noqa: BLE001
                pair = None
            series = _series.get(pair) if pair else None
            return _news.generate_signals(ohlc, sentiment_series=series,
                                          threshold=_thr)
        news_fn.factory = 'news_sentiment'
        # NOTE: params intentionally {} -- validate_strategy's perturbation
        # check would otherwise try REGISTRY['news_sentiment'] (not a
        # registered factory) and fail the candidate on a KeyError.
        news_fn.params = {}
        return news_fn
    return _strats.make_strategy(family, **spec.get('params', {}))


def _spec_label(spec):
    if spec.get('family') == 'composite':
        parts = '+'.join('%s%s' % (c['family'], c['params'])
                         for c in spec.get('components', []))
        return 'composite(%s)' % parts
    return '%s%s' % (spec.get('family'), spec.get('params'))


# Families the paper loop cannot run at trade time (it has OHLC only,
# no live sentiment series and no live flow series).
_NON_PROMOTABLE_FAMILIES = ('news_sentiment', 'flow_momentum', 'flow_leader')


def _is_promotable(spec):
    """True when a validated spec can be promoted into strategy.json
    AND the paper loop can actually run it (it needs OHLC only).
    news_sentiment and flow families are NOT promotable: the paper
    loop has no live external data at trade time, so they would go
    flat. Composites promote only when every component is
    OHLC-computable."""
    family = spec.get('family')
    if family in _NON_PROMOTABLE_FAMILIES:
        return False
    try:
        registry = _strats.REGISTRY
    except Exception:
        return family == 'ema_cross'
    if family == 'composite':
        comps = spec.get('components') or []
        return bool(comps) and all(
            c.get('family') in registry
            and c.get('family') not in _NON_PROMOTABLE_FAMILIES
            for c in comps)
    return family in registry


def _promote_strategy(cfg, spec):
    """Write a validated winner into cfg (strategy.json) and return
    the promoted-to record. Keeps the legacy fast_ema/slow_ema keys
    in sync when the winner is ema_cross (backward compat for the
    self-dev dry-run and any EMA-only reader)."""
    family = spec.get('family')
    params = spec.get('params') or {}
    components = spec.get('components') or []
    cfg['strategy_family'] = family
    cfg['strategy_params'] = params
    cfg['strategy_components'] = components
    if family == 'ema_cross':
        cfg['fast_ema'] = params.get('fast', cfg.get('fast_ema', 12))
        cfg['slow_ema'] = params.get('slow', cfg.get('slow_ema', 26))
        cfg['name'] = 'EMA%s/%s crossover, H4' % (cfg['fast_ema'],
                                                  cfg['slow_ema'])
    elif family == 'composite':
        cfg['name'] = 'composite(%s), H4' % '+'.join(
            c.get('family', '?') for c in components)
    else:
        cfg['name'] = '%s, H4' % family
    return {'strategy_family': family, 'strategy_params': params,
            'strategy_components': components}


def _load_sentiment_by_pair(pairs, ts_by_pair):
    """Per-pair sentiment series from the intel pipeline, if any.

    The intel pipeline is currently DORMANT (last run Nov 27 05:41 UTC, no
    intel entries in the Ubuntu schedule.ini) and there is no forex news
    feed, so this normally returns {} and the news candidate is skipped
    (graceful degradation -- the news strategy stays flat until the
    pipeline is restarted, which is a scheduler change for Adam to
    approve). CRITICAL: when items DO exist, they pass through the
    misinformation gate BEFORE aggregation -- items are scored, unverified
    ones are dropped to the flagged log, and only verified items reach
    aggregate_sentiment. A news signal built on false information must
    never reach the framework. Returns ({pair: {bar_ts: score}},
    n_items, filter_report).
    """
    if not NEWS_OK:
        return {}, 0, {'status': 'news module unavailable'}
    # load_intel_items takes ONE path (file or dir), not a list.
    items = []
    try:
        for p in _sentiment.default_intel_paths():
            try:
                items += _sentiment.load_intel_items(p)
            except Exception:  # noqa: BLE001 - one bad source must not kill intel
                continue
    except Exception:  # noqa: BLE001 - no intel data is not fatal
        return {}, 0, {'status': 'no intel data'}
    if not items:
        return {}, 0, {'status': 'no intel items'}
    filter_report = {'status': 'no gate (misinformation module unavailable)',
                     'fetched': len(items)}
    if _bmisinfo is not None:
        scored = []
        for it in items:
            try:
                sc = _sentiment.score_text(
                    ((it.get('title') or '') + '. '
                     + (it.get('text') or '')).strip('. '))
                it = dict(it)
                it['score'] = sc['score']
                it['label'] = sc['label']
            except Exception:  # noqa: BLE001 - unscored items still filterable by label
                pass
            scored.append(it)
        dropped = []
        try:
            kept = _bmisinfo.filter_verified_sentiment(
                scored, flagged_log_path=FLAGGED_PATH, dropped=dropped)
            filter_report = {'status': 'ok', 'fetched': len(items),
                             'kept': len(kept), 'dropped': len(dropped),
                             'drop_reasons': dict(Counter(r for _, r in dropped))}
            print('evolve: news intel: %d items, misinformation gate kept '
                  '%d, dropped %d' % (len(items), len(kept), len(dropped)))
        except Exception as e:  # noqa: BLE001 - gate failure is logged, not fatal
            kept = scored
            filter_report = {'status': 'gate failed', 'error': str(e)[:200],
                             'fetched': len(items)}
            print('evolve: news intel: misinformation gate failed (%s); '
                  'using scored items unfiltered and flagging it' % e)
        items = kept
    out = {}
    for pair in pairs:
        try:
            series = _sentiment.aggregate_sentiment(items, pair, window=3600)
        except Exception:  # noqa: BLE001
            series = {}
        if series:
            out[pair] = series
    return out, len(items), filter_report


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
    REGISTRY without the data closure (flow series / sentiment live in
    the closure, not in ohlc), so it would see flat signals and
    false-fail. The fn built here carries params={} so the built-in
    check is skipped, and perturbation is run here with the closure
    attached, using the gate's own rule (net must stay positive and
    within 50% of base). Returns the validation dict (pass/reasons/
    details, with details["parameter_perturbation"] filled in).
    """
    fn = build_fn(family, params)
    fn.params = {}
    res = _val.validate_strategy(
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
                    pnet += _bt_backtest(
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
        base_fn = _strats.make_strategy(family, threshold=thr,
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


# --- daily free-data snapshot (datasources) -------------------------------
SNAPSHOT_PATH = os.path.join(STATE, 'free-snapshot.json')
SNAPSHOT_TTL_S = 20 * 3600  # refresh at most ~once a day per loop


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


def _refresh_free_snapshot():
    """Refresh the daily free-data snapshot if the cache is stale.

    Calls datasources.fetch_all_free_snapshot() (16 no-account fetchers)
    + the Farside ETF scraper (BTC/ETH, own 24h cache). Cached
    ~20h so the evolve runs stay cheap; no new scheduled job. Returns
    {"status": fresh|cached|failed|unavailable, "summary": {...}}.
    Never raises; a failed refresh falls back to the stale cache.
    """
    if not DATASOURCES_OK:
        return {"status": "datasources unavailable"}
    now = time.time()
    if os.path.exists(SNAPSHOT_PATH):
        try:
            cached = json.load(open(SNAPSHOT_PATH))
            age = now - cached.get("fetched_at_epoch", 0)
            if age < SNAPSHOT_TTL_S:
                return {"status": "cached", "age_h": round(age / 3600, 1),
                        "summary": cached.get("summary")}
        except Exception:  # noqa: BLE001 - corrupt cache: refresh below
            pass
    try:
        snap = _dsrc.fetch_all_free_snapshot()
        farside = {}
        for asset in ("btc", "eth"):
            try:
                farside[asset] = _scrapers.scrape_farside_etf_flows(asset)
            except Exception as exc:  # noqa: BLE001
                farside[asset] = {"ok": False, "error": str(exc)}
        summary = _snapshot_summary(snap, farside)
        payload = {"fetched_at_epoch": now, "fetched_at": now_iso(),
                   "snapshot": snap, "farside": farside, "summary": summary}
        tmp = SNAPSHOT_PATH + ".tmp"
        json.dump(payload, open(tmp, "w"), indent=1, default=str)
        os.replace(tmp, SNAPSHOT_PATH)
        print("evolve: free snapshot refreshed (%d/%d sources ok)"
              % (summary["n_ok"], summary["n_ok"] + summary["n_failed"]))
        return {"status": "fresh", "summary": summary}
    except Exception as exc:  # noqa: BLE001 - fall back to stale cache
        if os.path.exists(SNAPSHOT_PATH):
            try:
                cached = json.load(open(SNAPSHOT_PATH))
                return {"status": "stale-cache", "error": str(exc)[:200],
                        "summary": cached.get("summary")}
            except Exception:  # noqa: BLE001
                pass
        return {"status": "failed", "error": str(exc)[:200]}


# --- daily flow candidate (forex) -----------------------------------------
# Yahoo symbols for the 7 majors (per the flows module's own FX table).
FX_YAHOO = {"EUR_USD": "EURUSD=X", "USD_JPY": "USDJPY=X",
            "GBP_USD": "GBPUSD=X", "USD_CHF": "USDCHF=X",
            "AUD_USD": "AUDUSD=X", "USD_CAD": "USDCAD=X",
            "NZD_USD": "NZDUSD=X"}
# Cross-market flow proxies (Yahoo daily OHLCV -> flow_proxy).
FLOW_YAHOO = {"equities_us": "SPY", "equities_nasdaq": "QQQ",
              "dollar": "UUP", "bonds_us_long": "TLT", "gold": "GLD",
              "equities_asia": "EWJ"}
FLOWS_ANALYSIS_JSON = "/root/cios/botlib/out/flows-analysis-2026-11-28.json"


def _read_saved_lead():
    """The one measured FX lead, from the saved flows analysis.

    Asian equities flow -> EUR price, lag 2, r = -0.41 (n=64). The flows
    agent flags it as weak / likely noise until the gate says otherwise;
    it is wired here ONLY as a candidate for the gate to judge, never
    as a live signal. Falls back to the cited value if the file is gone.
    """
    fallback = {"from_market": "equities_asia", "corr": -0.41}
    try:
        d = json.load(open(FLOWS_ANALYSIS_JSON))
        lead = d.get("best_lagged_lead") or {}
        if isinstance(lead, dict) and lead.get("from") == "equities_asia":
            return {"from_market": "equities_asia",
                    "corr": float(lead.get("corr", -0.41))}
        for e in (d.get("leads_top15") or []):
            if e.get("from") == "equities_asia" \
                    and "euro" in str(e.get("to", "")):
                return {"from_market": "equities_asia",
                        "corr": float(e.get("corr", -0.41))}
    except Exception:  # noqa: BLE001
        pass
    return fallback


def _forex_flow_candidate(rng, tried, n_candidates_tested):
    """Evaluate ONE daily flow-leader candidate for EUR_USD.

    Forex has no free volume anywhere (no FX pair volume on any free
    source), so a per-pair own-flow momentum signal is not supportable;
    the only measured FX flow lead is Asia equities flow -> EUR (lag 2,
    r=-0.41, weak). Daily closes come from Yahoo (free, no key) so this
    works even while OANDA is down. The candidate is validated through
    the same gate and recorded as a trial, but kept OUT of the H4
    promotion pool (daily pips are not comparable to H4 pips).
    Returns a result dict, or None + a note when data is missing.
    """
    if not FLOWS_OK:
        return None, "flows module unavailable"
    tried_keys = {(t.get("family"),
                   tuple(sorted((t.get("params") or {}).items())))
                  for t in tried}
    # Fetch daily closes (FX + cross-market proxies).
    series = {}
    for pair, sym in FX_YAHOO.items():
        r = _bflows.fetch_free_daily(sym, range="3mo")
        if r.get("error") or not r.get("close"):
            continue
        series[pair] = r
    if "EUR_USD" not in series:
        return None, "no Yahoo daily closes for EUR_USD"
    cross = {}
    for key, sym in FLOW_YAHOO.items():
        r = _bflows.fetch_free_daily(sym, range="3mo")
        if r.get("error") or not r.get("close"):
            continue
        cross[key] = r
    if "equities_asia" not in cross:
        return None, "no Yahoo daily series for equities_asia (the lead source)"
    # Align on common trading dates.
    common = set(series["EUR_USD"]["dates"])
    for r in list(series.values()) + list(cross.values()):
        common &= set(r.get("dates") or [])
    common = sorted(common)
    if len(common) < 30:
        return None, "only %d common daily dates (< 30)" % len(common)
    idx = {d: i for i, d in enumerate(common)}

    def _aligned(r, key="close"):
        vals = r.get(key) or []
        dates = r.get("dates") or []
        pos = {d: i for i, d in enumerate(dates)}
        return [vals[pos[d]] for d in common]

    daily_ohlc = {}
    closes = _aligned(series["EUR_USD"])
    highs = _aligned(series["EUR_USD"], "high")
    lows = _aligned(series["EUR_USD"], "low")
    import datetime as _dt
    ts = [_dt.datetime.strptime(d, "%Y-%m-%d").replace(
        tzinfo=_dt.timezone.utc).timestamp() for d in common]
    daily_ohlc["EUR_USD"] = {"close": closes, "high": highs, "low": lows,
                             "ts": ts, "pair": ["EUR_USD"] * len(closes)}
    flows = {}
    for key, r in cross.items():
        c = _aligned(r)
        h = _aligned(r, "high")
        l = _aligned(r, "low")
        v = _aligned(r, "volume")
        flows[key] = _bflows.flow_proxy(c, v, h, l)
    flows_by_pair = {"EUR_USD": flows}
    closes_by_pair = {"EUR_USD": closes}
    lead = _read_saved_lead()
    if lead["from_market"] not in flows:
        return None, "lead market %s has no flow series" % lead["from_market"]
    lead_map = [lead]
    # Sample one spec (documented ranges: threshold 0.3-1.0, lookback 3-10).
    spec = None
    for _ in range(20):
        cand = {"family": "flow_leader",
                "params": {"threshold": round(rng.uniform(0.3, 1.0), 2),
                           "lookback": rng.randint(3, 10),
                           "asset": "EUR_USD"}}
        key = (cand["family"], tuple(sorted(cand["params"].items())))
        if key not in tried_keys:
            spec = cand
            break
    if spec is None:
        return None, "flow_leader specs exhausted (all tried)"
    build = _flow_build_fn(flows_by_pair, closes_by_pair, lead_map)
    costs = {"EUR_USD": {"spread_pips": SPREAD, "pip_size": 0.0001}}
    try:
        metrics = _backtest_pips(daily_ohlc, build("flow_leader",
                                                   spec["params"]), costs)
        validation = _validate_with_manual_perturb(
            daily_ohlc, build, "flow_leader", spec["params"], costs,
            n_candidates_tested)
    except Exception as exc:  # noqa: BLE001
        return {"spec": spec, "label": "flow_leader%s" % spec["params"],
                "kind": "daily-flow", "metrics": {"pips_net": 0.0,
                                                 "profit_factor": 0.0,
                                                 "trades": 0},
                "validation_pass": False,
                "validation_reasons": ["evaluation failed: %s" % exc]}, None
    _trials.record_trial(TRIALS_PATH, spec, validation)
    label = "flow_leader%s" % spec["params"]
    print("evolve: tested %-60s pips=%s pf=%s trades=%s gate=%s %s"
          % ("DAILY " + label, metrics["pips_net"],
             metrics["profit_factor"], metrics["trades"],
             "PASS" if validation.get("pass") else "FAIL",
             "; ".join(validation.get("reasons") or [])))
    return {"spec": spec, "label": label, "kind": "daily-flow",
            "metrics": metrics,
            "validation_pass": bool(validation.get("pass")),
            "validation_reasons": list(validation.get("reasons") or [])}, None


def _perception_metrics(pips_list):
    """Perception (signal accuracy) from a list of per-trade net pips.
    Returns win_rate (%), expectancy (mean net pips/trade), profit_factor,
    and trade count. Size-neutral: pips do not depend on position size,
    so these compare fairly across candidates and against the current
    config at any risk sizing (including 1% max aggression)."""
    n = len(pips_list)
    if n == 0:
        return {'win_rate': 0.0, 'expectancy_pips': 0.0,
                'profit_factor': 0.0, 'trades': 0}
    wins = [p for p in pips_list if p > 0]
    gw = sum(wins)
    gl = sum(-p for p in pips_list if p <= 0)
    pf = gw / gl if gl > 0 else (float('inf') if gw > 0 else 0.0)
    return {'win_rate': round(100.0 * len(wins) / n, 1),
            'expectancy_pips': round(sum(pips_list) / n, 2),
            'profit_factor': round(pf, 2) if pf != float('inf') else pf,
            'trades': n}


def _beats_current(best_metrics, cur_metrics):
    """Full promotion gate (job #878): a candidate must beat the current
    config on every axis -- >25% more net pips, profit factor > 1.2, AND
    better perception (higher win rate AND higher expectancy in pips).
    Perception is what makes 1% risk sizing survivable: at max aggression
    the cost of a wrong signal is much higher, so the bot must pick
    winners better, not just trade bigger."""
    return bool(
        best_metrics.get('pips_net', 0.0)
        > cur_metrics.get('pips_net', 0.0) * (1 + PROMOTE_MARGIN)
        and best_metrics.get('profit_factor', 0.0) > PROMOTE_MIN_PF
        and best_metrics.get('win_rate', 0.0) > cur_metrics.get('win_rate', 0.0)
        and best_metrics.get('expectancy_pips', 0.0)
        > cur_metrics.get('expectancy_pips', 0.0))


def _backtest_pips(ohlc_by_asset, strategy_fn, costs_by_asset):
    """Aggregate botlib backtest across pairs -> pips_net, profit_factor,
    trades, win_rate, expectancy_pips.

    Pips are summed per pair (each pair's pnl / its pip size), matching
    the old evaluate() semantics -- the botlib backtester was verified to
    agree exactly with evaluate() on shared synthetic closes. win_rate and
    expectancy_pips are the perception metrics (job #878): signal accuracy
    measured in size-neutral pips, comparable at any risk sizing."""
    tot_pips = 0.0
    gw = gl = 0.0
    trades = 0
    pips_list = []
    for pair, ohlc in ohlc_by_asset.items():
        res = _bt_backtest(ohlc, strategy_fn(ohlc),
                           cost=costs_by_asset[pair])
        trades += res['n_trades']
        if res['total_pips'] is not None:
            tot_pips += res['total_pips']
        for t in res['trades']:
            p = t.get('net_pips', 0.0)
            pips_list.append(p)
            if p > 0:
                gw += p
            else:
                gl += -p
    pf = gw / gl if gl > 0 else (float('inf') if gw > 0 else 0.0)
    perc = _perception_metrics(pips_list)
    return {'pips_net': round(tot_pips, 1),
            'profit_factor': round(pf, 2) if pf != float('inf') else pf,
            'trades': trades,
            'win_rate': perc['win_rate'],
            'expectancy_pips': perc['expectancy_pips']}


# --- LLM advisor (Adam, 2026-11-30: all evolves use the LLM backend) ------
# One cios-model call per run, proposing up to LLM_MAX_CANDIDATES fresh
# candidate specs from the run's own self-analysis directives +
# failure-ledger summary. Every proposal goes through the SAME backtest +
# 5-check gate as sampled candidates and is recorded as a trial; a bad
# proposal is rejected by the gate. The call routes through
# botlib.model_call (quota chain, xai excluded). Any failure returns []
# and the run continues exactly as before.
LLM_MAX_CANDIDATES = 3
LLM_MAX_TOKENS = 600
LLM_TIMEOUT_S = 180
LLM_STRATEGY_CLASSES = ("scalping", "swing", "position", "aggressive_growth")


def _clip_value(lo, hi, v):
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return None
    if isinstance(lo, int) and isinstance(hi, int):
        return int(min(hi, max(lo, round(float(v)))))
    return float(min(hi, max(lo, float(v))))


def _clean_params(family, params):
    """Clip params to _PARAM_RANGES; fill missing ones with the midpoint."""
    ranges = (getattr(_strats, "_PARAM_RANGES", {}) or {}).get(family) or {}
    if not ranges:
        return None
    out = {}
    for name, (lo, hi) in ranges.items():
        if name in (params or {}):
            v = _clip_value(lo, hi, params[name])
            if v is None:
                return None
            out[name] = v
        else:
            out[name] = _clip_value(lo, hi, (lo + hi) / 2.0)
    return out


def _spec_key(spec):
    """Frozen identity for dedup against the trials record."""
    if not isinstance(spec, dict):
        return None
    if spec.get("family") == "composite":
        comps = []
        for c in spec.get("components") or []:
            if not isinstance(c, dict):
                return None
            comps.append((c.get("family"),
                          tuple(sorted((c.get("params") or {}).items()))))
        return ("composite", tuple(sorted(comps)))
    return (spec.get("family"),
            tuple(sorted((spec.get("params") or {}).items())))


def _validate_llm_spec(spec, disabled_families, tried_keys):
    """Clean one LLM-proposed spec; None if it is not a usable candidate."""
    if not isinstance(spec, dict):
        return None
    ranges = getattr(_strats, "_PARAM_RANGES", {}) or {}
    family = spec.get("family")
    if family == "composite":
        comps = spec.get("components") or []
        if not comps:
            return None
        clean_comps = []
        for c in comps:
            if not isinstance(c, dict):
                return None
            cf = c.get("family")
            if (cf not in ranges or cf in disabled_families
                    or cf == "pairs_zscore"):
                return None
            cp = _clean_params(cf, c.get("params") or {})
            if cp is None:
                return None
            w = c.get("weight", 1.0)
            clean_comps.append({"family": cf, "params": cp,
                                "weight": float(w) if isinstance(w, (int, float))
                                and not isinstance(w, bool) else 1.0})
        out = {"family": "composite", "components": clean_comps}
        if _spec_key(out) in tried_keys:
            return None
        cls = spec.get("strategy_class")
        if cls in LLM_STRATEGY_CLASSES:
            out["strategy_class"] = cls
        return out
    if (family not in ranges or family in disabled_families
            or family == "pairs_zscore"):
        return None
    params = _clean_params(family, spec.get("params") or {})
    if params is None:
        return None
    out = {"family": family, "params": params}
    if _spec_key(out) in tried_keys:
        return None
    cls = spec.get("strategy_class")
    out["strategy_class"] = cls if cls in LLM_STRATEGY_CLASSES else "swing"
    return out


def _extract_json(text):
    """Best-effort JSON object extraction (fallback when _model is absent)."""
    if not text or not isinstance(text, str):
        return None
    s = text.strip()
    if s.startswith("```"):
        lines = s.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        s = "\n".join(lines).strip()
    start = s.find("{")
    end = s.rfind("}")
    if start < 0 or end <= start:
        return None
    try:
        obj = json.loads(s[start:end + 1])
    except Exception:
        return None
    return obj if isinstance(obj, dict) else None


def llm_propose_candidates(cfg, directives, disabled_families, tried,
                           log=print, call_fn=None):
    """One LLM call proposing up to LLM_MAX_CANDIDATES fresh specs.

    Returns (specs, report). Never raises; any failure returns ([], report)
    and the run continues without LLM input.
    """
    report = {"enabled": bool(MODEL_OK), "called": False, "proposed": 0,
              "accepted": 0, "rationale": "", "error": ""}
    if not BOTLIB_OK or _strats is None:
        report["enabled"] = False
        report["error"] = "botlib unavailable"
        return [], report
    if call_fn is None and (not MODEL_OK or _model is None):
        report["enabled"] = False
        report["error"] = "model_call unavailable"
        return [], report
    ranges = getattr(_strats, "_PARAM_RANGES", {}) or {}
    fams = [f for f in ranges
            if f not in (disabled_families or []) and f != "pairs_zscore"]
    if not fams:
        report["error"] = "no families available"
        return [], report
    tried_keys = set()
    for t in (tried or []):
        k = _spec_key(t)
        if k is not None:
            tried_keys.add(k)
    table = "; ".join(
        "%s: %s" % (f, ", ".join("%s %s-%s" % (p, lo, hi)
                                 for p, (lo, hi) in ranges[f].items()))
        for f in sorted(fams))
    cur_family = cfg.get("strategy_family") or "ema_cross"
    cur_params = cfg.get("strategy_params") or {}
    prompt = (
        "You are tuning a paper-trading forex bot (H4 bars, 7 majors). "
        "Reply with JSON only, no prose.\n"
        "Current strategy: %s %s\n"
        "Self-analysis directives from live paper trades: %s\n"
        "Disabled families (never propose these): %s\n"
        "Available families and parameter ranges: %s\n"
        "Rules: reply ONLY {\"candidates\": [{\"family\": ..., \"params\": {...}, "
        "\"strategy_class\": \"swing\"}, ...], \"rationale\": \"...\"}. "
        "Propose at most %d candidates, each from the available families, "
        "parameters inside the ranges. Prefer families the directives focus "
        "on and parameters that fix the losing patterns; do not re-propose "
        "the current strategy. strategy_class must be one of scalping, "
        "swing, position, aggressive_growth. Rationale under 200 characters."
        % (cur_family, json.dumps(cur_params, sort_keys=True),
           json.dumps(directives)[:600] or "none",
           ", ".join(disabled_families or []) or "none",
           table, LLM_MAX_CANDIDATES))
    try:
        if call_fn is not None:
            text = call_fn(prompt)
            if _model is not None:
                obj = _model.extract_json(text)
            else:
                obj = _extract_json(text)
        else:
            text = _model.call_model(prompt, max_tokens=LLM_MAX_TOKENS,
                                     timeout=LLM_TIMEOUT_S, log=log)
            obj = _model.extract_json(text) if text else None
    except Exception as exc:  # noqa: BLE001 - advisor never blocks evolve
        report["error"] = "%s: %s" % (type(exc).__name__, str(exc)[:120])
        return [], report
    if not text:
        report["error"] = "no reply from backend"
        return [], report
    report["called"] = True
    cands = (obj or {}).get("candidates") or []
    if not isinstance(cands, list):
        report["error"] = "reply had no candidate list"
        return [], report
    report["proposed"] = len(cands)
    rationale = (obj or {}).get("rationale")
    if isinstance(rationale, str) and rationale.strip():
        report["rationale"] = rationale.strip()[:200]
    specs = []
    for cand in cands:
        if len(specs) >= LLM_MAX_CANDIDATES:
            break
        clean = _validate_llm_spec(cand, disabled_families or [], tried_keys)
        if clean is not None and clean not in specs:
            specs.append(clean)
            tried_keys.add(_spec_key(clean))
    report["accepted"] = len(specs)
    if specs:
        log("LLM advisor: %d candidate(s) proposed (%s)"
            % (len(specs), report["rationale"][:120]))
    else:
        log("LLM advisor: no usable candidates in reply; continuing without them")
    return specs, report



# --- Exit-policy gate (ATR trailing profit lock, 2026-12-02) --------------
# Exit-policy candidates (atr_trail_mult x atr_trail_arm_mult) are replayed
# through exit_replay (paper_loop exit semantics on H4 candles) under the
# incumbent strategy's signals. Promotion uses the SAME gate as strategy
# promotion (_beats_current: >25% net pips, PF > 1.2, better win rate and
# expectancy) plus a minimum-trades floor. No candidate passes -> the live
# paper config keeps atr_trail_mult=0 (trailing lock inert). Trials are
# recorded like every other candidate (KEEP-TRYING: the grid re-runs each
# evolve cycle against fresh candles).

EXIT_TRAIL_GRID = [(tm, am)
                   for tm in (0.5, 0.75, 1.0, 1.5, 2.0, 2.5, 3.0)
                   for am in (0.5, 1.0, 1.5)]
EXIT_MIN_TRADES = 10


def _exit_policy_gate(ohlc_by_asset, cur_fn, cfg, rec):
    import exit_replay
    signals = {}
    for pair, ohlc in ohlc_by_asset.items():
        try:
            signals[pair] = cur_fn(ohlc)
        except Exception:
            signals[pair] = [0] * len(ohlc.get('close') or [])
    base_cfg = {k: cfg.get(k) for k in
                ('atr_period', 'atr_stop_mult', 'atr_target_mult', 'spread_pips')}
    base_cfg['atr_trail_mult'] = float(cfg.get('atr_trail_mult') or 0.0)
    base_cfg['atr_trail_arm_mult'] = float(cfg.get('atr_trail_arm_mult') or 0.5)
    incumbent = exit_replay.replay_metrics(ohlc_by_asset, signals, base_cfg)
    rec['exit_policy_incumbent'] = incumbent
    best = None
    passed_cells = {}
    for tm, am in EXIT_TRAIL_GRID:
        if tm == base_cfg['atr_trail_mult'] and am == base_cfg['atr_trail_arm_mult']:
            continue
        cand_cfg = dict(base_cfg, atr_trail_mult=tm, atr_trail_arm_mult=am)
        m = exit_replay.replay_metrics(ohlc_by_asset, signals, cand_cfg)
        passed = bool(m['trades'] >= EXIT_MIN_TRADES and m['pips_net'] > 0
                      and _beats_current(m, incumbent))
        if BOTLIB_OK:
            _trials.record_trial(
                TRIALS_PATH,
                {'family': 'exit_policy',
                 'params': {'atr_trail_mult': tm, 'atr_trail_arm_mult': am}},
                {'pass': passed,
                 'reasons': [] if passed else
                 ['exit-policy gate: does not beat incumbent exit policy'],
                 'details': {'full': {'n_trades': m['trades'],
                                      'net': m['pips_net'],
                                      'profit_factor': m['profit_factor']},
                             'exit_policy_metrics': m,
                             'incumbent_metrics': incumbent}})
        if passed:
            passed_cells[(tm, am)] = m
        if passed and (best is None or m['pips_net'] > best[2]['pips_net']):
            best = (tm, am, m)
    rec['exit_policy_promoted'] = False
    rec['exit_policy_400bar_best'] = (
        {'atr_trail_mult': best[0], 'atr_trail_arm_mult': best[1]} if best else None)
    # Ariel 2026-12-02 02:23 ET: "live in paper after proven". The 400-bar
    # same-candle replay above is recorded for reference only. The lock is
    # enabled ONLY by lock_proof.arbitrate(): ~3y OANDA H4+H1 walk-forward
    # (lagged H1 trailing rule, the one paper_loop runs), bar B1-B9 in
    # lock_proof.py, passing on 2 evolve runs >=2.5h apart, tests + PaperGuard
    # OK. It also switches the lock off after 2 failed runs. Fails closed.
    # Paper only; writes the enable time + a board note.
    try:
        import lock_proof
        best = lock_proof.arbitrate(cfg, None, passed_cells, rec)
    except Exception as exc:  # noqa: BLE001 - fail closed, never stall evolve
        best = None
        rec['lock_proof_error'] = '%s: %s' % (type(exc).__name__, exc)
        print('evolve: lock-proof error (%s); lock unchanged' % rec['lock_proof_error'])
    if best is not None:
        tm, am, m = best
        cfg['atr_trail_mult'] = tm
        cfg['atr_trail_arm_mult'] = am
        json.dump(cfg, open(STRATEGY_PATH, 'w'), indent=1)
        rec['exit_policy_promoted'] = True
        rec['exit_policy_promoted_to'] = {
            'atr_trail_mult': tm, 'atr_trail_arm_mult': am, 'metrics': m}
        print('evolve: exit-policy gate PROMOTED atr_trail_mult=%s '
              'atr_trail_arm_mult=%s (pips_net=%.1f vs incumbent %.1f)'
              % (tm, am, m['pips_net'], incumbent['pips_net']))
    else:
        print('evolve: exit-policy gate: no trailing-lock candidate beat '
              'the incumbent (incumbent pips_net=%.1f, trades=%d); '
              'live config unchanged' % (incumbent['pips_net'],
                                         incumbent['trades']))
    return rec


def main():
    PaperGuard().check()
    cfg = json.load(open(STRATEGY_PATH))
    pairs = cfg['pairs']
    seed = int(time.time())
    rec = {'at': now_iso(), 'seed': seed, 'pairs_evaluated': [],
           'botlib_ok': BOTLIB_OK, 'botlib_error': BOTLIB_ERROR,
           'optional_modules': _optional_modules_status(),
           'promoted': False}

    # --- 1. self-analysis (runs even when there is no candle data) -----
    if BOTLIB_OK:
        try:
            sa = run_self_analysis(cfg)
            rec['self_analysis'] = {
                'n_live_trades': sa['n_live_trades'],
                'directives': sa['directives']}
            print('evolve: self-analysis: %d live trades; directives=%s'
                  % (sa['n_live_trades'], json.dumps(sa['directives'])))
        except Exception as e:  # noqa: BLE001 - never block the run
            rec['self_analysis'] = {'error': '%s: %s' % (type(e).__name__, e)}
            print('evolve: self-analysis failed (%s); continuing' % e)
    else:
        print('evolve: botlib unavailable (%s); no evaluation, no promotion'
              % BOTLIB_ERROR)
        json.dump(rec, open(EVOLVE_PATH, 'w'), indent=1)
        return 0

    # --- failure analysis (runs even when there is no candle data) -----
    try:
        fail_cycle = _failure_cycle(cfg)
        rec['failure_analysis'] = fail_cycle
        print('evolve: failure analysis: %d failures in ledger, %d new losing '
              'trades appended; disabled families=%s; rules applied=%d, noted=%d'
              % (fail_cycle.get('n_failures', 0),
                 fail_cycle.get('trade_failures_appended', 0),
                 fail_cycle.get('disabled_families'),
                 len(fail_cycle.get('rules_applied') or []),
                 len(fail_cycle.get('rules_noted') or [])))
    except Exception as e:  # noqa: BLE001 - never block the run
        fail_cycle = {'status': 'failed', 'error': str(e)[:200],
                      'disabled_families': []}
        rec['failure_analysis'] = fail_cycle
        print('evolve: failure analysis failed (%s); continuing' % e)
    disabled_families = fail_cycle.get('disabled_families') or []

    # --- daily free-data snapshot (cached ~20h; cheap after first fetch) --
    try:
        rec['free_snapshot'] = _refresh_free_snapshot()
    except Exception as e:  # noqa: BLE001 - snapshot must never block evolve
        rec['free_snapshot'] = {'status': 'failed', 'error': str(e)[:200]}
        print('evolve: free snapshot failed (%s); continuing' % e)

    # --- carry/yield advisory feed (staking+LP scanner; advisory only) --
    try:
        rec["carry_feed"] = load_carry_feed()
        print("evolve: carry feed: %s" % json.dumps(
            {k: v for k, v in rec["carry_feed"].items() if k != "pairs_context"}))
    except Exception as e:  # noqa: BLE001 - feed must never block evolve
        rec["carry_feed"] = {"status": "failed", "error": str(e)[:200]}
        print("evolve: carry feed failed (%s); continuing" % e)

    # --- data: prefer fresh candles; fall back to the paper loop's cache
    closes_by_pair = {}
    ts_by_pair = {}
    try:
        client = OandaReadOnlyClient()
        for pair in pairs:
            d = client.candles(pair, granularity='H4', count=400, price='M')
            candles = [c for c in d.get('candles', []) if c.get('complete')]
            closes = [float(c['mid']['c']) for c in candles]
            if len(closes) >= 60:
                closes_by_pair[pair] = closes
                try:
                    ts_by_pair[pair] = [
                        datetime.fromisoformat(
                            c['time'].replace('Z', '+00:00')).timestamp()
                        for c in candles]
                except Exception:  # noqa: BLE001 - timestamps are best-effort
                    pass
    except Exception as e:
        print('evolve: fresh candles unavailable (%s); using cache' % str(e)[:120])
    if len(closes_by_pair) < 3:
        try:
            cache = json.load(open(CACHE))
            for pair in pairs:
                if pair in cache and len(cache[pair].get('closes', [])) >= 60:
                    closes_by_pair[pair] = cache[pair]['closes']
        except Exception:
            pass
    if len(closes_by_pair) < 3:
        print('evolve: no usable candle data (API down and no cache); no evaluation, no promotion')
        rec['no_data'] = True
        json.dump(rec, open(EVOLVE_PATH, 'w'), indent=1)
        return 0
    rec['pairs_evaluated'] = sorted(closes_by_pair.keys())

    # ohlc dicts for botlib (closes only: high/low = close, so the ATR
    # volatility-regime check in the gate sees a single regime -- documented
    # limitation of closes-only H4 data; all other checks run normally).
    # The 'pair' list lets the news candidate pick its sentiment series.
    ohlc_by_asset = {}
    for pair, closes in closes_by_pair.items():
        d = {'close': list(closes), 'high': list(closes),
             'low': list(closes), 'pair': [pair] * len(closes)}
        if pair in ts_by_pair and len(ts_by_pair[pair]) == len(closes):
            d['ts'] = ts_by_pair[pair]
        ohlc_by_asset[pair] = d
    costs_by_asset = {pair: {'spread_pips': cfg.get('spread_pips', SPREAD),
                             'pip_size': pip(pair)}
                      for pair in closes_by_pair}

    # --- 2. fresh candidates (never retry what the trials record holds) --
    tried = _trials.load_trials(TRIALS_PATH)
    # record_trial stores params=None for composite specs (they carry
    # 'components' instead); sample_candidates' _spec_key calls
    # params.items() and crashes on None -- normalise to {} here.
    tried = [{'family': t.get('family'), 'params': t.get('params') or {},
              'components': t.get('components'),
              'strategy_class': t.get('strategy_class')}
             for t in tried if isinstance(t, dict)]
    directives = (rec.get('self_analysis') or {}).get('directives') or {}
    # Directives name strategies by display name (e.g. the config's name),
    # not by botlib family: map the current strategy's name to its family.
    _name_to_family = {cfg.get('name'):
                       cfg.get('strategy_family') or 'ema_cross'}
    dropped = {_name_to_family.get(d, d)
               for d in (directives.get('drop') or [])}
    focus = [_name_to_family.get(f, f) for f in (directives.get('focus') or [])
             if _name_to_family.get(f, f) in _strats.REGISTRY
             and _name_to_family.get(f, f) not in dropped
             and _name_to_family.get(f, f) != 'pairs_zscore'
             and _name_to_family.get(f, f) not in disabled_families]
    pool = [f for f in _strats.REGISTRY if f not in dropped
            and f != 'pairs_zscore'  # needs close2; not applicable to FX
            and f not in ('flow_momentum', 'flow_leader')
            and f not in disabled_families]
    # ^ flow families are daily-bar strategies; evaluated separately below.
    # sample_candidates() only samples _PARAM_RANGES families, so the
    # registered news/flow/valuation/relationship/social families in
    # REGISTRY are never sampled for the H4 pool anyway.
    rng = random.Random(seed)
    sampled = _strats.sample_candidates(
        families=focus or pool, rng=rng, tried=tried, n=12)
    # Select >=6 spanning >=3 families, with >=1 composite.
    selected = []
    seen_families = set()

    def _take(spec):
        if spec not in selected:
            selected.append(spec)
            seen_families.add(spec.get('family'))

    for spec in sampled:  # composite first
        if spec.get('family') == 'composite':
            _take(spec)
            break
    for spec in sampled:
        if len(selected) >= N_CANDIDATES:
            break
        if spec.get('family') not in seen_families or len(seen_families) < MIN_FAMILIES:
            _take(spec)
    for spec in sampled:
        if len(selected) >= N_CANDIDATES:
            break
        _take(spec)
    # Always keep one ema_cross candidate in the mix as a baseline
    # (strategy.json can now hold any family, but the EMA crossover is
    # the incumbent and the cheapest baseline to beat) -- unless live
    # self-analysis dropped ema_cross (live outranks backtest).
    if ('ema_cross' not in dropped
            and not any(s.get('family') == 'ema_cross' for s in selected)):
        ema = _strats.sample_candidates(families=['ema_cross'], rng=rng,
                                         tried=tried, n=1)
        if ema:
            selected[-1] = ema[0]
    specs = selected[:N_CANDIDATES]
    # Per-class candidates: one fresh spec from EACH class every run, so
    # every horizon keeps a champion (best is kept PER CLASS, not just
    # one global best). pairs_zscore needs close2 and never applies to
    # FX; disabled families are skipped.
    for cls in ('scalping', 'swing', 'position', 'aggressive_growth'):
        try:
            class_specs = _strats.sample_candidates(
                strategy_class=cls, rng=rng, tried=tried, n=2)
        except Exception as e:  # noqa: BLE001
            print('evolve: class %s sampling failed (%s); continuing' % (cls, e))
            continue
        for spec in class_specs:
            if spec.get('family') in disabled_families \
                    or spec.get('family') == 'pairs_zscore' \
                    or spec in specs:
                continue
            specs.append(spec)
            break

    # --- LLM advisor candidates (one backend call; same gate as the rest) --
    llm_specs = []
    llm_report = {"enabled": MODEL_OK, "called": False, "accepted": 0}
    try:
        llm_specs, llm_report = llm_propose_candidates(
            cfg, directives, disabled_families, tried, log=print)
    except Exception as e:  # noqa: BLE001 - advisor never blocks evolve
        llm_report = {"enabled": MODEL_OK, "called": False, "accepted": 0,
                      "error": "%s: %s" % (type(e).__name__, str(e)[:200])}
        print('evolve: LLM advisor failed (%s); continuing' % e)
    for spec in llm_specs:
        if spec not in specs:
            specs.append(spec)
    rec['llm_candidates'] = llm_report

    # --- news candidate (only when sentiment data actually exists) -------
    sentiment_by_pair, n_intel_items, news_filter = _load_sentiment_by_pair(
        sorted(closes_by_pair.keys()), ts_by_pair)
    rec['intel_items'] = n_intel_items
    rec['news_filter'] = news_filter
    rec['sentiment_pairs'] = sorted(sentiment_by_pair.keys())
    news_added = False
    if sentiment_by_pair and any('ts' in ohlc_by_asset[p]
                                 for p in sentiment_by_pair):
        news_spec = {'family': 'news_sentiment',
                     'params': {'threshold': 0.2},
                     'strategy_class': 'swing'}
        specs.append(news_spec)
        news_added = True
    elif NEWS_OK:
        print('evolve: no usable per-pair sentiment series '
              '(intel dormant / no forex feed); news candidate skipped, '
              'news strategy stays flat by design')
    rec['news_candidate'] = news_added

    # --- 3+4. backtest + gate every candidate; record every trial -------
    results = []
    for spec in specs:
        label = _spec_label(spec)
        try:
            fn = _build_strategy_fn(spec, sentiment_by_pair)
        except Exception as e:  # noqa: BLE001
            print('evolve: candidate %s could not be built (%s)' % (label, e))
            continue
        try:
            metrics = _backtest_pips(ohlc_by_asset, fn, costs_by_asset)
            validation = _val.validate_strategy(
                ohlc_by_asset, fn, cost=None, costs_by_asset=costs_by_asset,
                n_candidates_tested=len(specs))
        except Exception as e:  # noqa: BLE001 - a broken candidate is a failed trial
            print('evolve: candidate %s evaluation failed (%s)' % (label, e))
            validation = {'pass': False,
                          'reasons': ['evaluation failed: %s' % e],
                          'details': {}}
            metrics = {'pips_net': 0.0, 'profit_factor': 0.0, 'trades': 0}
        _trials.record_trial(TRIALS_PATH, spec, validation)
        results.append({'spec': spec, 'label': label, 'metrics': metrics,
                        'validation_pass': bool(validation.get('pass')),
                        'validation_reasons': list(validation.get('reasons') or [])})
        print('evolve: tested %-60s pips=%s pf=%s trades=%s wr=%s%% exp=%s gate=%s %s'
              % (label, metrics['pips_net'], metrics['profit_factor'],
                 metrics['trades'], metrics.get('win_rate'),
                 metrics.get('expectancy_pips'),
                 'PASS' if validation.get('pass') else 'FAIL',
                 '; '.join(validation.get('reasons') or [])))
    rec['candidates'] = results
    rec['best_per_class'] = _best_per_class(results)
    if llm_specs:
        llm_results = [{'label': r['label'],
                        'validation_pass': r['validation_pass'],
                        'metrics': r['metrics'],
                        'validation_reasons': r.get('validation_reasons') or []}
                       for r in results if r['spec'] in llm_specs]
        rec['llm_candidates']['results'] = llm_results
        rec['llm_candidates']['accepted_labels'] = [r['label'] for r in llm_results]
    # Every gate rejection this run goes into the failure ledger so the
    # next cycle's analysis sees it (append-only, never rewritten).
    rejections = [(r['spec'], '; '.join(r.get('validation_reasons') or []))
                  for r in results if not r.get('validation_pass')]
    rec['gate_rejections_appended'] = _append_gate_rejections(rejections)
    # --- daily flow candidate (separate pool: daily bars, not H4) --------
    # Kept OUT of the H4 promotion pool (daily pips are not comparable
    # to H4 pips); recorded as a trial and reported either way.
    flow_result, flow_note = _forex_flow_candidate(
        rng, tried, len(results) + 1)
    rec['daily_candidates'] = [flow_result] if flow_result else []
    if flow_result and not flow_result.get('validation_pass'):
        rec['gate_rejections_appended'] = rec.get('gate_rejections_appended', 0) \
            + _append_gate_rejections(
                [(flow_result['spec'],
                  '; '.join(flow_result.get('validation_reasons') or []))])
    if flow_note:
        rec['daily_candidates_note'] = flow_note
        print('evolve: daily flow candidate skipped (%s)' % flow_note)
    if not results:
        print('evolve: no candidates could be evaluated; no promotion')
        json.dump(rec, open(EVOLVE_PATH, 'w'), indent=1)
        return 0

    # --- 5. promotion: existing thresholds + must have passed the gate --
    # The current strategy is whatever strategy.json names (family/params),
    # not hardcoded ema_cross. Built the same way candidates are built.
    cur_family = cfg.get('strategy_family') or 'ema_cross'
    cur_params = dict(cfg.get('strategy_params') or {})
    if cur_family == 'ema_cross':
        cur_params.setdefault('fast', cfg.get('fast_ema', 12))
        cur_params.setdefault('slow', cfg.get('slow_ema', 26))
    cur_spec = {'family': cur_family, 'params': cur_params,
                'components': cfg.get('strategy_components') or []}
    cur_fn = _build_strategy_fn(cur_spec, sentiment_by_pair)
    cur = _backtest_pips(ohlc_by_asset, cur_fn, costs_by_asset)
    cur['family'] = cur_family
    cur['fast'] = cur_params.get('fast')
    cur['slow'] = cur_params.get('slow')
    rec['current'] = cur
    # Exit-policy (trailing profit lock) gate: independent of the strategy
    # promotion below; writes strategy.json only on a gate pass.
    try:
        _exit_policy_gate(ohlc_by_asset, cur_fn, cfg, rec)
    except Exception as exc:  # noqa: BLE001 - never stall the evolve run
        rec['exit_policy_error'] = '%s: %s' % (type(exc).__name__, exc)
        print('evolve: exit-policy gate error (%s); live config unchanged'
              % rec['exit_policy_error'])
    passed = [r for r in results if r['validation_pass']]
    passed.sort(key=lambda r: -r['metrics']['pips_net'])
    best = passed[0] if passed else None
    rec['best_validated'] = (best['label'] if best else None)
    if best is not None:
        beats = _beats_current(best['metrics'], cur)
        rec['best_beats_current'] = bool(beats)
        rec['perception_gate'] = {
            'best_win_rate': best['metrics'].get('win_rate'),
            'cur_win_rate': cur.get('win_rate'),
            'best_expectancy_pips': best['metrics'].get('expectancy_pips'),
            'cur_expectancy_pips': cur.get('expectancy_pips'),
            'win_rate_better': bool(best['metrics'].get('win_rate', 0.0) > cur.get('win_rate', 0.0)),
            'expectancy_better': bool(best['metrics'].get('expectancy_pips', 0.0) > cur.get('expectancy_pips', 0.0)),
        }
        if beats and _is_promotable(best['spec']):
            # Do not rewrite strategy.json when the winner IS the
            # current strategy (same family/params/components).
            _same = (best['spec'].get('family') == cur_spec['family']
                     and (best['spec'].get('params') or {}) == cur_params
                     and (best['spec'].get('components') or [])
                     == (cfg.get('strategy_components') or []))
            if not _same:
                rec['promoted_to'] = _promote_strategy(cfg, best['spec'])
                json.dump(cfg, open(STRATEGY_PATH, 'w'), indent=1)
                rec['promoted'] = True
            else:
                rec['promoted'] = False
                rec['promotion_blocked'] = (
                    'best validated winner is already the current strategy')
        elif beats:
            # Validated winner, but not promotable into strategy.json
            # (news/flow families need live external data the paper
            # loop does not have at trade time).
            rec['promoted'] = False
            rec['promotion_blocked'] = (
                'validated winner %s is not promotable: %s needs live '
                'external data the paper loop does not have'
                % (best['label'], best['spec'].get('family')))
    json.dump(rec, open(EVOLVE_PATH, 'w'), indent=1)
    print('evolve: evaluated %d candidates on %d pairs; current %s '
          'pips_net=%.1f pf=%.2f wr=%.1f%% exp=%.2f; best validated=%s; promoted=%s'
          % (len(results), len(closes_by_pair), cur_family,
             cur['pips_net'], cur['profit_factor'],
             cur.get('win_rate'), cur.get('expectancy_pips'),
             rec['best_validated'], rec['promoted']))
    return 0


if __name__ == '__main__':
    sys.exit(main())
