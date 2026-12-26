"""Genome-parameterised version of the 1.0.0 features and ensemble.

With DEFAULT_GENOME these reproduce market.feat and strategies.ensemble
exactly (tested). Used by both the paper worker and the backtester.
"""

from __future__ import annotations

import statistics


def min_rows(g: dict) -> int:
    return max(30, int(g["mom_lb"]), int(g["z_win"]), int(g["vol_win"]))


def features(rows, g: dict) -> dict:
    if len(rows) < min_rows(g):
        return {}
    c = [float(x[4]) for x in rows]
    v = [float(x[6]) for x in rows]
    zw, vw, lb = int(g["z_win"]), int(g["vol_win"]), int(g["mom_lb"])
    win = c[-zw:]
    mean = statistics.mean(win)
    sd = statistics.pstdev(win) or 1e-12
    out = {
        "price": c[-1],
        "ret": c[-1] / c[-2] - 1,
        "mom": c[-1] / c[-lb] - 1,
        "z": (c[-1] - mean) / sd,
        "vr": v[-1] / (statistics.mean(v[-vw:]) or 1e-12),
        "range": (max(win) - min(win)) / mean,
    }
    # Extra TA (optional genes default to 0, so they do not change the score
    # unless evolve assigns a weight). Failures must not drop the core feats.
    try:
        from krakenbot.indicators import compute
        snap = compute(rows)
        for k in ("rsi", "macd", "macd_signal", "macd_hist", "ema9", "ema21",
                  "ema_cross", "atr", "atr_pct", "percent_b", "rvol"):
            out[k] = snap.get(k)
    except Exception:
        pass
    return out


def score(a: dict, b: dict, g: dict, fng_value=50):
    s = 0.0
    why = []
    if a["mom"] > 0 and b["mom"] > 0:
        s += g["w_trend"]; why.append("multi_timeframe_trend")
    if a["mom"] > g["breakout_mom"] and a["range"] > g["breakout_range"]:
        s += g["w_breakout"]; why.append("breakout_volatility")
    if a["vr"] > g["vr_min"] and a["ret"] > 0:
        s += g["w_volume"]; why.append("volume_confirmation")
    if g["z_lo"] < a["z"] < g["z_hi"] and a["ret"] > 0:
        s += g["w_meanrev"]; why.append("mean_reversion")
    if a["ret"] > 0:
        s += g["w_momentum"]; why.append("momentum")
    if a["range"] > g["volregime_range"]:
        s += g["w_volregime"]; why.append("volatility_regime")
    # New TA / F&G genes default to 0, so this block is a no-op today and
    # DEFAULT_GENOME still matches strategies.ensemble exactly.
    if any(float(g.get(k, 0) or 0) for k in ("w_rsi", "w_macd", "w_ema_cross", "w_atr", "w_bbands", "w_rvol", "w_fng")):
        from krakenbot.indicators import flags
        fl = flags(a, fng_value)
        for gene, flag in (("w_rsi", "rsi"), ("w_macd", "macd"), ("w_ema_cross", "ema_cross"),
                           ("w_atr", "atr"), ("w_bbands", "bbands"), ("w_rvol", "rvol"),
                           ("w_fng", "fng")):
            w = float(g.get(gene, 0) or 0)
            if w and fl.get(flag):
                s += w
                why.append(flag)
    return min(s, 1), why
