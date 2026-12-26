"""Continuous failure analysis — the accumulating memory of what fails.

The evolve loop is only as good as its memory of failure.  This module
is the persistent, append-only failure ledger plus the analysis that
turns the ledger into concrete decision-rule changes.

Paper-trading bots only (Kraken crypto arm + OANDA forex arm).  Paper
only — never live trading, never real money.

Design (CONTINUOUS and ACCUMULATING, not per-cycle):

* The ledger is one JSONL file.  The caller appends one record per
  failure — every losing trade, every false-positive-gate rejection,
  every wrong prediction, every signal misfire — and re-runs
  ``analyze_failures(load_failures(path))`` whenever it wants lessons.
  Lessons are always computed over the WHOLE ledger history, so a
  pattern that takes weeks to recur is still caught.  The caller never
  recomputes anything from scratch itself: append, reload, analyse.
* A pattern is only reported once it has >= 3 occurrences
  (``MIN_OCCURRENCES``).  One or two failures are noise; three is the
  first signal that something systematic is wrong.
* ``decision_rule_changes`` turns lessons into structured, actionable
  rules the evolve loop can apply directly — disable / avoid / tighten /
  retest — never vague advice.  Each rule carries its evidence and a
  confidence so the loop (and the false-positive gate) can weigh it.

Failure record schema (all fields optional except ``kind``)::

    {at, kind, strategy, asset, regime, what_happened, assumed, actual,
     signal, loss}

* ``kind``: 'losing_trade' | 'gate_rejection' | 'wrong_prediction' |
  'signal_misfire'.
* ``what_happened``: free text, what actually occurred.
* ``assumed``: the assumption the decision rested on (what we believed).
* ``actual``: what turned out to be true (why the assumption was wrong).
* ``signal``: the signal / indicator that misled, if any
  (e.g. 'rsi', 'ema_cross', 'momentum').
* ``loss``: numeric loss in price units (positive magnitude) or 0 for
  non-trade failures such as gate rejections.
* ``regime``: market regime label at the time ('trending', 'ranging',
  'volatile', ...).  Unknown regimes are grouped under 'unknown' and
  never reported as a regime pattern on their own.

Wiring (for the evolve loops — see the run log for the full hooks):

* Kraken arm: convert each ``PAPER_EXIT`` with pnl < 0 in
  ``journal.jsonl`` with ``trade_to_failure`` and append it; convert
  each ``OPPORTUNITY_REJECTED`` / ``RISK_REJECTED`` / ``FILTER_REJECTED``
  that the loop later judges wrong with ``gate_rejection_to_failure``.
* Forex arm: same, from its paper-loop state / self-analysis report.
* Then, once per evolve cycle: ``lessons =
  analyze_failures(load_failures(LEDGER))`` and feed
  ``decision_rule_changes(lessons)`` into candidate generation
  (a disabled strategy/regime combination is excluded from sampling)
  and into the trials record.

This module is deliberately independent of ``self_analysis``: that
module analyses *trades*; this one analyses *failures of any kind*,
including gate rejections and wrong predictions that never became
trades, and it accumulates across cycles instead of summarising one
batch.
"""

import json
import os
import time
from collections import Counter, defaultdict

__all__ = [
    "KINDS", "MIN_OCCURRENCES",
    "record_failure", "load_failures",
    "analyze_failures", "decision_rule_changes",
    "trade_to_failure", "gate_rejection_to_failure",
]

KINDS = ("losing_trade", "gate_rejection", "wrong_prediction",
         "signal_misfire")

MIN_OCCURRENCES = 3

# Confidence thresholds on the evidence behind a rule change.
_HIGH_COUNT = 10      # >= 10 occurrences -> high confidence (if loss also material)
_MEDIUM_COUNT = 5     # >= 5 occurrences -> medium confidence


def _now_iso():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def record_failure(record_path, failure):
    """Append one failure record to the JSONL ledger (created if needed).

    ``failure`` is a dict with at least ``kind`` (one of ``KINDS``);
    ``at`` defaults to now (UTC, ISO).  Unknown extra fields are kept
    verbatim.  Returns the record written.  Raises ``ValueError`` for
    an unknown ``kind`` — a mistyped kind would silently split a
    pattern in two, so fail loudly instead.
    """
    if not isinstance(failure, dict):
        raise ValueError("failure must be a dict")
    kind = failure.get("kind")
    if kind not in KINDS:
        raise ValueError(f"unknown failure kind: {kind!r} "
                         f"(known: {list(KINDS)})")
    record = {
        "at": failure.get("at") or _now_iso(),
        "kind": kind,
        "strategy": failure.get("strategy"),
        "asset": failure.get("asset"),
        "regime": failure.get("regime"),
        "what_happened": failure.get("what_happened"),
        "assumed": failure.get("assumed"),
        "actual": failure.get("actual"),
        "signal": failure.get("signal"),
        "loss": float(failure.get("loss") or 0.0),
    }
    # Keep any extra caller-supplied fields (e.g. exit reason, gate name).
    for key, value in failure.items():
        if key not in record:
            record[key] = value
    parent = os.path.dirname(os.path.abspath(record_path))
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(record_path, "a", encoding="utf-8") as f:
        f.write(json.dumps(record) + "\n")
    return record


def load_failures(record_path):
    """Read the full failure ledger.  Returns ``[]`` when the file does
    not exist.  Malformed lines are skipped (the ledger is append-only
    and must never crash the loop on one bad line)."""
    if not os.path.exists(record_path):
        return []
    out = []
    with open(record_path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                rec = json.loads(line)
            except json.JSONDecodeError:
                continue
            if isinstance(rec, dict) and rec.get("kind") in KINDS:
                out.append(rec)
    return out


def _pattern_key(rec, dims):
    return tuple(rec.get(d) or "unknown" for d in dims)


def _summarise_group(records, dims):
    """Summarise one group of failures into a pattern dict."""
    losses = [float(r.get("loss") or 0.0) for r in records]
    total_loss = sum(losses)
    assumed = Counter(r.get("assumed") for r in records
                      if r.get("assumed"))
    actual = Counter(r.get("actual") for r in records
                     if r.get("actual"))
    signals = Counter(r.get("signal") for r in records
                      if r.get("signal"))
    happened = Counter(r.get("what_happened") for r in records
                       if r.get("what_happened"))
    kinds = Counter(r.get("kind") for r in records)
    dims_dict = {d: (records[0].get(d) or "unknown") for d in dims}
    top_assumed, top_assumed_n = assumed.most_common(1)[0] if assumed \
        else (None, 0)
    top_actual, top_actual_n = actual.most_common(1)[0] if actual \
        else (None, 0)
    if top_assumed and top_actual:
        why = (f"assumed {top_assumed!r} ({top_assumed_n}/{len(records)}) "
               f"but actual was {top_actual!r} ({top_actual_n}/"
               f"{len(records)})")
    elif top_assumed:
        why = f"assumed {top_assumed!r} ({top_assumed_n}/{len(records)})"
    elif top_actual:
        why = f"actual was {top_actual!r} ({top_actual_n}/{len(records)})"
    else:
        why = "no assumption recorded — record 'assumed'/'actual' on future failures"
    return {
        **dims_dict,
        "count": len(records),
        "total_loss": total_loss,
        "avg_loss": (total_loss / len(records)) if records else 0.0,
        "kinds": dict(kinds),
        "what_happened": happened.most_common(1)[0][0] if happened else None,
        "why": why,
        "top_assumed": top_assumed,
        "top_actual": top_actual,
        "top_signal": signals.most_common(1)[0][0] if signals else None,
        "signal_counts": dict(signals),
    }


# Grouping dimensions, in priority order.  A pattern is reported under
# the most specific dimension that reaches MIN_OCCURRENCES; the same
# failures may also appear under a broader dimension, which is intended
# — the loop needs both "strategy X fails in ranging markets" and
# "ranging markets fail overall".
_GROUPINGS = (
    ("strategy", "regime"),
    ("strategy", "signal"),
    ("strategy", "asset"),
    ("signal", "regime"),
    ("kind", "strategy"),
    ("strategy",),
    ("regime",),
    ("signal",),
    ("asset",),
    ("kind",),
)


def analyze_failures(failures):
    """Analyse the whole failure ledger and return lessons::

        {total_failures, by_kind, by_strategy, by_regime, by_signal,
         by_asset, patterns, notes}

    * ``patterns``: recurring failure patterns with >= 3 occurrences,
      each ``{strategy, regime, signal, kind, count, total_loss,
      avg_loss, what_happened, why, ...}`` (keys present only for the
      dimensions the pattern was grouped on), sorted by total loss
      descending, then count descending.
    * ``by_strategy`` / ``by_regime`` / ``by_signal`` / ``by_asset``:
      per-dimension totals ``{count, total_loss}`` (all failures, not
      just patterns).
    * ``notes``: explains what was skipped, e.g. too few failures for
      any pattern yet.

    The analysis is a pure function of the ledger: appending new
    failures and re-running it accumulates lessons automatically.
    """
    failures = list(failures or [])
    by_kind = dict(Counter(f.get("kind") for f in failures))
    by_strategy = {}
    by_regime = {}
    by_signal = {}
    by_asset = {}
    for dim, store in (("strategy", by_strategy), ("regime", by_regime),
                       ("signal", by_signal), ("asset", by_asset)):
        groups = defaultdict(list)
        for f in failures:
            groups[f.get(dim) or "unknown"].append(f)
        for key, recs in groups.items():
            store[key] = {
                "count": len(recs),
                "total_loss": sum(float(r.get("loss") or 0.0)
                                  for r in recs),
            }
    patterns = []
    seen = set()
    for dims in _GROUPINGS:
        groups = defaultdict(list)
        for f in failures:
            groups[_pattern_key(f, dims)].append(f)
        for key, recs in groups.items():
            if len(recs) < MIN_OCCURRENCES:
                continue
            # Skip the degenerate 'unknown' group: failures with no
            # strategy/regime/signal recorded carry no actionable
            # pattern, and would otherwise swamp the real ones.
            if all(v == "unknown" for v in key):
                continue
            # Skip a multi-dimension group whose only known values
            # are strategy and/or kind: the ("strategy",) / ("kind",)
            # / ("kind", "strategy") groupings already cover it, and
            # reporting e.g. (strategy=X, regime=unknown) alongside
            # (strategy=X) is pure duplication.
            known_dims = {d for d, v in zip(dims, key)
                          if v != "unknown"}
            if (len(dims) > 1 and dims != ("kind", "strategy")
                    and not (known_dims - {"strategy", "kind"})):
                continue
            dedup = (dims, key)
            if dedup in seen:
                continue
            seen.add(dedup)
            pat = _summarise_group(recs, dims)
            pat["dimensions"] = list(dims)
            patterns.append(pat)
    patterns.sort(key=lambda p: (-p["total_loss"], -p["count"]))
    notes = []
    if len(failures) < MIN_OCCURRENCES:
        notes.append(
            f"only {len(failures)} failure(s) on record; no pattern "
            f"can reach the {MIN_OCCURRENCES}-occurrence threshold yet")
    elif not patterns:
        notes.append(
            f"{len(failures)} failure(s) on record but no (strategy, "
            f"regime, signal) combination recurs "
            f"{MIN_OCCURRENCES}+ times yet")
    return {
        "total_failures": len(failures),
        "by_kind": by_kind,
        "by_strategy": by_strategy,
        "by_regime": by_regime,
        "by_signal": by_signal,
        "by_asset": by_asset,
        "patterns": patterns,
        "notes": notes,
    }


def _confidence(pattern):
    """Confidence in a rule change from a pattern's evidence."""
    if pattern["count"] >= _HIGH_COUNT and pattern["total_loss"] > 0:
        return "high"
    if pattern["count"] >= _MEDIUM_COUNT:
        return "medium"
    return "low"


def _evidence(pattern):
    dims = " / ".join(
        f"{d}={pattern[d]}" for d in pattern.get("dimensions", ())
        if pattern.get(d) not in (None, "unknown"))
    return (f"{pattern['count']} occurrences, total loss "
            f"{pattern['total_loss']:.4g} "
            f"(avg {pattern['avg_loss']:.4g}); {dims}; "
            f"{pattern['why']}")


def decision_rule_changes(lessons):
    """Turn lessons (from ``analyze_failures``) into structured rule
    changes the evolve loop can apply::

        [{rule, action, target, evidence, confidence}]

    * ``action``: 'disable' | 'avoid' | 'tighten' | 'retest'.
    * ``target``: ``{strategy, regime, signal, asset}`` (keys present
      only where the pattern pins them down).
    * ``rule``: concrete and actionable, e.g. 'disable strategy X in
      ranging markets' — never vague ('be careful', 'improve X').
    * ``confidence``: 'high' | 'medium' | 'low', from the evidence
      counts (see ``_confidence``).

    Rules are emitted most-specific first: a (strategy, regime) rule
    before a (strategy) rule for the same strategy, so the loop can
    apply the narrowest applicable rule and keep the strategy alive
    elsewhere.  Duplicate rules (same rule text) are emitted once.
    """
    patterns = (lessons or {}).get("patterns", []) or []
    out = []
    seen_rules = set()

    def _emit(rule, action, target, pattern):
        if rule in seen_rules:
            return
        seen_rules.add(rule)
        out.append({
            "rule": rule,
            "action": action,
            "target": {k: v for k, v in target.items()
                       if v not in (None, "unknown")},
            "evidence": _evidence(pattern),
            "confidence": _confidence(pattern),
        })

    for pat in patterns:
        dims = pat.get("dimensions", [])
        strategy = pat.get("strategy")
        regime = pat.get("regime")
        signal = pat.get("signal")
        asset = pat.get("asset")
        kind = pat.get("kind")
        strat = strategy not in (None, "unknown")
        reg = regime not in (None, "unknown")
        sig = signal not in (None, "unknown")
        ass = asset not in (None, "unknown")
        if strat and reg:
            _emit(f"disable strategy {strategy} in {regime} markets",
                  "disable",
                  {"strategy": strategy, "regime": regime}, pat)
            _emit(f"retest strategy {strategy} in {regime} markets "
                  f"with a regime filter (e.g. ADX/ATR) before "
                  f"re-enabling it",
                  "retest",
                  {"strategy": strategy, "regime": regime}, pat)
        elif strat and sig:
            _emit(f"avoid signal {signal} for strategy {strategy}",
                  "avoid",
                  {"strategy": strategy, "signal": signal}, pat)
            _emit(f"retest strategy {strategy} without signal "
                  f"{signal} (or with a confirmation filter) before "
                  f"re-enabling it",
                  "retest",
                  {"strategy": strategy, "signal": signal}, pat)
        elif sig and reg:
            _emit(f"avoid signal {signal} in {regime} markets",
                  "avoid",
                  {"signal": signal, "regime": regime}, pat)
        elif strat and ass:
            _emit(f"avoid asset {asset} for strategy {strategy}",
                  "avoid",
                  {"strategy": strategy, "asset": asset}, pat)
            _emit(f"retest strategy {strategy} on {asset} with "
                  f"asset-specific parameters before re-enabling it",
                  "retest",
                  {"strategy": strategy, "asset": asset}, pat)
        elif strat and kind == "gate_rejection":
            _emit(f"retest strategy {strategy}: it keeps failing the "
                  f"false-positive gate — retest with different "
                  f"parameters before proposing it again",
                  "retest",
                  {"strategy": strategy, "kind": kind}, pat)
        elif strat:
            _emit(f"tighten risk for strategy {strategy}: reduce "
                  f"position size and tighten the ATR stop until its "
                  f"loss rate improves",
                  "tighten",
                  {"strategy": strategy}, pat)
            _emit(f"retest strategy {strategy} with different "
                  f"parameters; if it still loses, drop it",
                  "retest",
                  {"strategy": strategy}, pat)
        elif reg:
            _emit(f"avoid trading in {regime} markets until a "
                  f"regime-specific strategy passes the gate",
                  "avoid",
                  {"regime": regime}, pat)
        elif sig:
            _emit(f"avoid signal {signal}: it misleads repeatedly — "
                  f"require a second confirming signal before acting "
                  f"on it",
                  "avoid",
                  {"signal": signal}, pat)
        elif ass:
            _emit(f"reduce exposure to asset {asset}: it concentrates "
                  f"the losses — retest it with asset-specific "
                  f"parameters or drop it from the universe",
                  "avoid",
                  {"asset": asset}, pat)
        elif kind == "signal_misfire":
            _emit("require a second confirming signal before acting "
                  "on any single-signal entry",
                  "tighten", {"kind": kind}, pat)
        elif kind == "wrong_prediction":
            _emit("retest the prediction step on out-of-sample data "
                  "before trusting its forecasts again",
                  "retest", {"kind": kind}, pat)
    return out


# ------------------------------------------------------- wiring helpers

def trade_to_failure(trade, what_happened=None, assumed=None,
                     actual=None, signal=None, regime=None):
    """Convert a losing trade dict into a failure record (not yet
    appended — pass the result to ``record_failure``).

    Accepts the flexible trade fields ``self_analysis`` uses
    (``strategy``, ``asset``/``pair``/``symbol``, ``pnl``/``net``,
    ``regime``).  ``loss`` is the positive magnitude of a negative
    pnl; a non-losing trade raises ``ValueError`` (only failures
    belong in the ledger).
    """
    pnl = trade.get("pnl", trade.get("net"))
    if pnl is None:
        raise ValueError("trade has no pnl/net to judge")
    pnl = float(pnl)
    if pnl >= 0:
        raise ValueError("trade_to_failure is only for losing trades "
                         f"(pnl={pnl})")
    strategy = trade.get("strategy", "unknown")
    asset = (trade.get("asset") or trade.get("pair")
             or trade.get("symbol"))
    return {
        "kind": "losing_trade",
        "strategy": strategy,
        "asset": asset,
        "regime": regime if regime is not None else trade.get("regime"),
        "what_happened": what_happened or (
            f"losing trade on {asset or 'unknown asset'} "
            f"(pnl {pnl:.4g})"),
        "assumed": assumed,
        "actual": actual,
        "signal": signal or trade.get("signal"),
        "loss": -pnl,
        "at": trade.get("at") or trade.get("exit_ts") or trade.get("ts"),
    }


def gate_rejection_to_failure(spec, reason, what_happened=None,
                              assumed=None, actual=None):
    """Convert a false-positive-gate rejection into a failure record.

    ``spec`` is a candidate spec ``{'family': ..., 'params': {...}}``;
    ``reason`` is the gate's rejection reason.  Gate rejections carry
    no monetary loss (``loss`` 0.0) — their cost is a wasted candidate
    and, repeated, a family that keeps failing the gate.
    """
    return {
        "kind": "gate_rejection",
        "strategy": (spec or {}).get("family", "unknown"),
        "asset": None,
        "regime": None,
        "what_happened": what_happened or (
            f"candidate {spec.get('family')} rejected by the "
            f"false-positive gate: {reason}"),
        "assumed": assumed or "candidate would pass the gate",
        "actual": actual or f"gate rejected it: {reason}",
        "signal": None,
        "loss": 0.0,
    }
