"""Builtin ensemble (traded) and shadow research score (journal only)."""

from __future__ import annotations

from . import indicators as ind


def ensemble(a, b):
    score = 0.
    why = []
    if a['mom'] > 0 and b['mom'] > 0:
        score += .28
        why.append('multi_timeframe_trend')
    if a['mom'] > .004 and a['range'] > .006:
        score += .18
        why.append('breakout_volatility')
    if a['vr'] > 1.15 and a['ret'] > 0:
        score += .16
        why.append('volume_confirmation')
    if -2 < a['z'] < -0.8 and a['ret'] > 0:
        score += .12
        why.append('mean_reversion')
    if a['ret'] > 0:
        score += .10
        why.append('momentum')
    if a['range'] > .01:
        score += .06
        why.append('volatility_regime')
    return min(score, 1), why


_WEIGHT_KEYS = (
    ("w_rsi", "rsi"),
    ("w_macd", "macd"),
    ("w_ema_cross", "ema_cross"),
    ("w_atr", "atr"),
    ("w_bbands", "bbands"),
    ("w_rvol", "rvol"),
    ("w_fng", "fng"),
)


def _round(x, n=6):
    if x is None:
        return None
    try:
        return round(float(x), n)
    except (TypeError, ValueError):
        return None


def shadow_terms(snap, fng_value, genome=None):
    """Gene-weighted shadow terms. Defaults to 0, so they never size today."""
    g = genome or {}
    fl = ind.flags(snap, fng_value)
    score = 0.0
    why = []
    for gene, flag in _WEIGHT_KEYS:
        w = float(g.get(gene, 0.0) or 0.0)
        if w and fl.get(flag):
            score += w
            why.append(flag)
    return min(score, 1.0), why, fl


def research_score(snap, fng_value):
    """Unweighted diagnostic (journal only): fraction of long-bias flags that fired."""
    fl = ind.flags(snap, fng_value)
    keys = [flag for _, flag in _WEIGHT_KEYS]
    hits = [k for k in keys if fl.get(k)]
    n = len(keys) or 1
    return min(len(hits) / n, 1.0), hits


def experimental_shadow(a, b, rows=None, genome=None, fng=None):
    """Research score journaled on SIGNAL. Never used for sizing or orders."""
    fng = fng or {"value": 50, "classification": "Neutral", "source": "fallback"}
    try:
        fv = float(fng.get("value", 50))
    except (TypeError, ValueError):
        fv = 50.0
    snap = ind.compute(rows) if rows else {}
    score, why, fl = shadow_terms(snap, fv, genome)
    research, rwhy = research_score(snap, fv)
    compact = {k: _round(snap.get(k)) for k in
               ("rsi", "macd", "macd_signal", "macd_hist", "ema9", "ema21",
                "ema_cross", "atr", "atr_pct", "percent_b", "rvol")}
    return {
        "status": "shadow_only",
        "score": round(score, 6),
        "reasons": why,
        "research_score": round(research, 6),
        "research_reasons": rwhy,
        "flags": fl,
        "indicators": compact,
        "fear_greed": {
            "value": fng.get("value", 50),
            "classification": fng.get("classification", "Neutral"),
            "source": fng.get("source", "fallback"),
        },
        "strategies": [k for k, _ in _WEIGHT_KEYS],
    }
