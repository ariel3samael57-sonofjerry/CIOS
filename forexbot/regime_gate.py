"""
Regime gate: ADX + vol percentile + HMM-lite -> sleeve weights & size multiplier.
Deterministic, no entries, propose-only.
"""
from __future__ import annotations
from dataclasses import dataclass
from typing import List, Tuple
import math


@dataclass(frozen=True)
class RegimeOutput:
    sleeve_weights: Tuple[float, float, float]  # trend, mean_rev, scalp
    size_mult: float
    regime_id: int  # 0=trend, 1=mean_rev, 2=chop


def _true_range(high: List[float], low: List[float], close: List[float]) -> List[float]:
    tr = [high[0] - low[0]]
    for i in range(1, len(close)):
        tr.append(max(high[i] - low[i],
                      abs(high[i] - close[i-1]),
                      abs(low[i] - close[i-1])))
    return tr


def _adx(high: List[float], low: List[float], close: List[float], period: int = 14) -> float:
    if len(close) < period + 1:
        return 0.0
    tr = _true_range(high, low, close)
    plus_dm = [0.0]
    minus_dm = [0.0]
    for i in range(1, len(close)):
        up = high[i] - high[i-1]
        down = low[i-1] - low[i]
        plus_dm.append(up if up > down and up > 0 else 0.0)
        minus_dm.append(down if down > up and down > 0 else 0.0)

    def _wilder(vals: List[float]) -> List[float]:
        out = [sum(vals[:period]) / period]
        for v in vals[period:]:
            out.append((out[-1] * (period - 1) + v) / period)
        return out

    atr = _wilder(tr)
    plus_di = [100 * p / a if a != 0 else 0.0 for p, a in zip(_wilder(plus_dm), atr)]
    minus_di = [100 * m / a if a != 0 else 0.0 for m, a in zip(_wilder(minus_dm), atr)]
    dx = [100 * abs(p - m) / (p + m) if (p + m) != 0 else 0.0 for p, m in zip(plus_di, minus_di)]
    adx_vals = _wilder(dx)
    return adx_vals[-1]


def _vol_percentile(close: List[float], lookback: int = 252) -> float:
    if len(close) < 20:
        return 0.5
    rets = [math.log(close[i] / close[i-1]) for i in range(1, len(close))]
    window = rets[-lookback:] if len(rets) >= lookback else rets
    if len(window) < 2:
        return 0.5
    cur_vol = math.sqrt(sum((r - sum(window)/len(window))**2 for r in window[-20:]) / 20)
    hist_vols = []
    for i in range(20, len(window)):
        seg = window[i-20:i]
        mu = sum(seg) / 20
        hist_vols.append(math.sqrt(sum((r - mu)**2 for r in seg) / 20))
    if not hist_vols:
        return 0.5
    rank = sum(1 for v in hist_vols if v <= cur_vol)
    return rank / len(hist_vols)


def _hmm_lite(close: List[float], n_states: int = 3) -> int:
    """Tiny HMM: fit Gaussian on log-returns, Viterbi decode last state."""
    if len(close) < 30:
        return 1
    rets = [math.log(close[i] / close[i-1]) for i in range(1, len(close))]
    # init: k-means on returns (1D)
    centers = [-0.001, 0.0, 0.001][:n_states]
    for _ in range(10):
        clusters = [[] for _ in range(n_states)]
        for r in rets:
            idx = min(range(n_states), key=lambda k: abs(r - centers[k]))
            clusters[idx].append(r)
        new_centers = []
        for c in clusters:
            new_centers.append(sum(c)/len(c) if c else 0.0)
        if all(abs(a-b) < 1e-8 for a,b in zip(centers, new_centers)):
            break
        centers = new_centers
    # emission variances
    vars_ = []
    for k in range(n_states):
        c = [r for r in rets if min(range(n_states), key=lambda j: abs(r - centers[j])) == k]
        mu = centers[k]
        vars_.append(sum((r-mu)**2 for r in c)/len(c) if c else 1e-6)
    # transition matrix (uniform prior, then count)
    trans = [[1.0/n_states]*n_states for _ in range(n_states)]
    states = [min(range(n_states), key=lambda k: abs(r - centers[k])) for r in rets]
    for i in range(1, len(states)):
        trans[states[i-1]][states[i]] += 1
    for row in trans:
        s = sum(row)
        for j in range(n_states):
            row[j] /= s
    # Viterbi (log-space)
    log_trans = [[math.log(p) for p in row] for row in trans]
    log_emiss = []
    for r in rets:
        row = []
        for k in range(n_states):
            v = vars_[k]
            row.append(-0.5*math.log(2*math.pi*v) - 0.5*(r-centers[k])**2/v)
        log_emiss.append(row)
    dp = [[-1e9]*n_states for _ in range(len(rets))]
    for k in range(n_states):
        dp[0][k] = log_emiss[0][k]
    for t in range(1, len(rets)):
        for k in range(n_states):
            best = max(dp[t-1][j] + log_trans[j][k] for j in range(n_states))
            dp[t][k] = best + log_emiss[t][k]
    return max(range(n_states), key=lambda k: dp[-1][k])


def regime_gate(high: List[float], low: List[float], close: List[float]) -> RegimeOutput:
    """
    Compute regime and return sleeve weights + size multiplier.
    Never emits entry signals.
    """
    adx_val = _adx(high, low, close)
    vol_pct = _vol_percentile(close)
    hmm_state = _hmm_lite(close)

    # Map HMM state -> base regime: 0 trend, 1 mean_rev, 2 chop
    # ADX > 25 + high vol% -> trend; ADX < 20 + low vol% -> mean_rev; else chop
    if adx_val > 25 and vol_pct > 0.6:
        regime = 0
    elif adx_val < 20 and vol_pct < 0.4:
        regime = 1
    else:
        regime = 2

    # HMM override: state 0=trend, 1=mean_rev, 2=chop (by center ordering)
    centers = [-0.001, 0.0, 0.001]
    ordered = sorted(range(3), key=lambda k: centers[k])
    hmm_regime = ordered[hmm_state]
    # Blend: 70% rule-based, 30% HMM
    if hmm_regime != regime:
        regime = hmm_regime  # simple: trust HMM on disagreement

    # Sleeve weights per regime
    weights = {
        0: (0.70, 0.15, 0.15),  # trend
        1: (0.15, 0.70, 0.15),  # mean_rev
        2: (0.20, 0.20, 0.60),  # chop -> scalp heavy
    }[regime]

    # Size multiplier: trend 1.0, mean_rev 0.8, chop 0.6
    size_mult = {0: 1.0, 1: 0.8, 2: 0.6}[regime]

    return RegimeOutput(sleeve_weights=weights, size_mult=size_mult, regime_id=regime)


# ---- tests ----
if __name__ == "__main__":
    # Synthetic trending market
    n = 300
    trend_close = [1.0]
    for i in range(1, n):
        trend_close.append(trend_close[-1] * (1 + 0.0005 + 0.0001 * math.sin(i/10)))
    trend_high = [c * 1.0002 for c in trend_close]
    trend_low = [c * 0.9998 for c in trend_close]

    out = regime_gate(trend_high, trend_low, trend_close)
    assert out.regime_id == 0, f"trend regime got {out.regime_id}"
    assert out.sleeve_weights[0] > 0.5, "trend weight should dominate"
    assert out.size_mult == 1.0

    # Mean-reverting
    mr_close = [1.0]
    for i in range(1, n):
        mr_close.append(1.0 + 0.005 * math.sin(i/5))
    mr_high = [c * 1.0005 for c in mr_close]
    mr_low = [c * 0.9995 for c in mr_close]

    out = regime_gate(mr_high, mr_low, mr_close)
    assert out.regime_id == 1, f"mr regime got {out.regime_id}"
    assert out.sleeve_weights[1] > 0.5
    assert out.size_mult == 0.8

    # Chop
    chop_close = [1.0]
    for i in range(1, n):
        chop_close.append(chop_close[-1] * (1 + 0.0001 * ((-1)**i)))
    chop_high = [c * 1.0003 for c in chop_close]
    chop_low = [c * 0.9997 for c in chop_close]

    out = regime_gate(chop_high, chop_low, chop_close)
    assert out.regime_id == 2, f"chop regime got {out.regime_id}"
    assert out.sleeve_weights[2] > 0.5
    assert out.size_mult == 0.6

    # Short data -> defaults
    out = regime_gate([1.0, 1.01], [0.99, 1.0], [1.0, 1.01])
    assert out.regime_id in (0,1,2)
    assert sum(out.sleeve_weights) == 1.0
    assert 0.5 <= out.size_mult <= 1.0

    print("All regime_gate tests passed")
