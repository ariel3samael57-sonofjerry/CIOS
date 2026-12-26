"""News-sentiment signal for the paper decision path (PAPER ONLY).

The webintel pipeline scores crypto news per pair (krakenbot.webintel) and
publishes it on the bus as ``research.webintel`` with ``validated: False``.
That flag is the contract: intel features carry zero weight until
replay/shadow validation says otherwise (see krakenbot.news_validate).

This module is the decision side of that contract:

* :func:`validation_status` / :func:`is_validated` read the validation
  verdict written by the validator (``~/cios/state/kraken-news-validation.json``).
  A verdict older than ``VALIDATION_MAX_AGE_S`` is stale and does not count.
* :func:`load_news` reads the latest bus webintel message (per-pair scores)
  together with the verdict. It never invents a score and never returns a
  usable signal for unvalidated or stale news.
* :func:`adjust_score` / :func:`apply_to_score` turn a validated per-pair
  news score into a bounded adjustment of the technical ensemble score.

Guarantees (all enforced here and covered by tests in test_news_signal.py):

* The news term is bounded: ``|adjustment| <= NEWS_CAP`` (0.10). The
  technical ensemble score must therefore be within 0.10 of ``min_conf``
  for the news to change an entry decision at all. News can never create a
  signal from a weak technical score, and it can never veto a strong one:
  it is one input among several, never the sole trigger and never a veto.
* News never places orders and never touches guards. It only adjusts the
  score that the existing technical path (min_conf, signal filter, risk
  entry, paper policy) already gates. All of those gates still run.
* Unvalidated or stale news is inert: :func:`apply_to_score` returns the
  score unchanged when the snapshot is not validated or has no weight.

The weight matches the advisory hint weight in
``decision_feedback.build_hints`` (0.1 when a webintel message is marked
validated), so the hints file and the live path agree.
"""

from __future__ import annotations

import json
import os
import time
from pathlib import Path

from . import bus

# Validated news moves the ensemble score by at most this much.
NEWS_WEIGHT = 0.10
# Hard cap on |adjustment|, whatever the weight or the raw score.
NEWS_CAP = 0.10
# News older than this is stale and ignored (webintel runs every ~6 h).
NEWS_MAX_AGE_S = 12 * 3600
# How long the paper worker caches a news snapshot before re-reading the bus.
NEWS_CACHE_S = 300
# A validation verdict older than this no longer counts (re-validate weekly).
VALIDATION_MAX_AGE_S = 7 * 86400

STATE = Path(os.environ.get("CIOS_STATE", Path.home() / "cios" / "state"))
VALIDATION_FILE = "kraken-news-validation.json"


def _state_dir(state_dir=None):
    """State dir, resolved at call time so tests can isolate it via CIOS_STATE."""
    if state_dir:
        return Path(state_dir)
    return Path(os.environ.get("CIOS_STATE", Path.home() / "cios" / "state"))


def validation_path(state_dir=None):
    """Path of the validation verdict written by krakenbot.news_validate."""
    return _state_dir(state_dir) / VALIDATION_FILE


def validation_status(state_dir=None):
    """The validation verdict dict, or None when there is none / it is unreadable."""
    try:
        rec = json.loads(validation_path(state_dir).read_text())
    except Exception:
        return None
    return rec if isinstance(rec, dict) else None


def is_validated(state_dir=None, now=None):
    """True only when a validation verdict says so and it is still fresh."""
    rec = validation_status(state_dir)
    if not rec or not rec.get("validated"):
        return False
    try:
        ts = float(rec.get("ts") or 0)
    except (TypeError, ValueError):
        return False
    now = time.time() if now is None else float(now)
    if now - ts > VALIDATION_MAX_AGE_S:
        return False
    try:
        return float(rec.get("weight") or 0) > 0
    except (TypeError, ValueError):
        return False


def validation_weight(state_dir=None, now=None):
    """The validated weight (NEWS_WEIGHT when validated, else 0.0)."""
    if not is_validated(state_dir, now=now):
        return 0.0
    rec = validation_status(state_dir) or {}
    try:
        return max(0.0, min(NEWS_CAP, float(rec.get("weight") or NEWS_WEIGHT)))
    except (TypeError, ValueError):
        return NEWS_WEIGHT


def load_news(bus_root=None, state_dir=None, now=None):
    """Latest webintel snapshot with its validation verdict.

    Returns ``{"ts", "coins", "validated", "weight", "age_s"}`` or None when
    there is no webintel message at all. ``coins`` maps pair -> score in
    [-1, 1]. The snapshot is inert unless ``validated`` is True and the
    caller checks :func:`usable` (or :func:`apply_to_score` does).
    """
    now = time.time() if now is None else float(now)
    try:
        msg = bus.latest("research.webintel", root=bus_root)
    except Exception:
        return None
    if not msg:
        return None
    payload = msg.get("payload") or {}
    coins = {}
    for pair, c in (payload.get("coins") or {}).items():
        s = pair_score({"coins": {pair: c}}, pair)
        if s is not None:
            coins[pair] = s
    return {
        "ts": float(msg.get("ts") or 0),
        "coins": coins,
        "validated": bool(is_validated(state_dir, now=now)),
        "weight": float(validation_weight(state_dir, now=now)),
        "age_s": max(0.0, now - float(msg.get("ts") or 0)),
    }


def usable(snapshot, now=None):
    """True only when the snapshot is validated, weighted and fresh."""
    if not snapshot:
        return False
    if not snapshot.get("validated"):
        return False
    try:
        weight = float(snapshot.get("weight") or 0)
    except (TypeError, ValueError):
        return False
    if weight <= 0:
        return False
    now = time.time() if now is None else float(now)
    try:
        age = now - float(snapshot.get("ts") or 0)
    except (TypeError, ValueError):
        return False
    return 0 <= age <= NEWS_MAX_AGE_S


def pair_score(snapshot, pair):
    """The news score for one pair from a snapshot, clipped to [-1, 1].

    Accepts the bus form ``{"score": float, "events": [...], "n": int}`` and
    a bare float. Returns None when the pair has no usable score.
    """
    if not snapshot:
        return None
    coins = snapshot.get("coins") or {}
    c = coins.get(pair)
    if c is None:
        return None
    s = c.get("score") if isinstance(c, dict) else c
    try:
        s = float(s)
    except (TypeError, ValueError):
        return None
    if s != s:  # NaN
        return None
    return max(-1.0, min(1.0, s))


def adjust_score(score, news_score, weight=NEWS_WEIGHT, cap=NEWS_CAP):
    """Apply the news term to a technical score.

    Returns ``(adjusted_score, adjustment)``. The adjustment is
    ``weight * news_score`` clipped to ``[-cap, +cap]``; the result is
    clamped to [0, 1]. A None/unusable news score leaves the score alone.
    """
    try:
        sc = float(score)
    except (TypeError, ValueError):
        return 0.0, 0.0
    if news_score is None:
        return sc, 0.0
    try:
        ns = max(-1.0, min(1.0, float(news_score)))
    except (TypeError, ValueError):
        return sc, 0.0
    try:
        adj = max(-float(cap), min(float(cap), float(weight) * ns))
    except (TypeError, ValueError):
        return sc, 0.0
    adj = round(adj, 6)
    return round(min(1.0, max(0.0, sc + adj)), 6), adj


def apply_to_score(score, why, news, pair, weight=None):
    """Apply the validated news term to an ensemble score (the wiring point).

    ``news`` is a snapshot from :func:`load_news`. Returns
    ``(score, adjustment, news_score, reasons)`` where ``reasons`` is the
    original reason list plus ``"news"`` when the adjustment is non-zero.
    The original ``why`` list is never mutated, and an unvalidated, stale
    or weightless snapshot leaves the score untouched.
    """
    why = list(why or [])
    if news is None or not usable(news):
        return score, 0.0, None, why
    ns = pair_score(news, pair)
    if ns is None:
        return score, 0.0, None, why
    if weight is None:
        w = news.get("weight") or NEWS_WEIGHT
    else:
        w = weight
    adj_score, adj = adjust_score(score, ns, weight=w)
    if adj:
        why = why + ["news"]
    return adj_score, adj, ns, why
