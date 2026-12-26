"""Advanced financial math — pure stdlib.

* GARCH(1,1) volatility modelling (method-of-moments / grid fit on log
  returns) plus an EWMA volatility forecast for comparison.
* Regime detection (trend / range / high-vol) from ADX + ATR percentile +
  rolling volatility, plus a 2-state regime persistence estimate.
* Position sizing: Kelly criterion (with fractional Kelly and a cap) and
  risk-of-ruin (gambler's-ruin formula).
* Mean-reversion half-life of an Ornstein-Uhlenbeck process (regression
  of the change on the lagged level).

Correlation / cointegration live in ``indicators`` (``rolling_correlation``,
``cointegration``) and are reused by the pairs strategy; half-life of a
cointegration spread is also available from ``cointegration``.
"""

import math
import statistics

from .indicators import adx, atr, volatility_regime, zscore

__all__ = [
    "garch_fit", "garch_forecast", "ewma_volatility",
    "forecast_volatility",
    "detect_regimes", "regime_persistence",
    "kelly_fraction", "risk_of_ruin",
    "ou_half_life",
]


def _log_returns(closes):
    return [math.log(closes[i] / closes[i - 1])
            for i in range(1, len(closes))]


# ---------------------------------------------------------------- GARCH

def garch_fit(returns, grid_alpha=(0.05, 0.10, 0.15, 0.20),
              grid_beta=(0.70, 0.80, 0.85, 0.90, 0.94)):
    """Fit a GARCH(1,1) to a list of log returns by grid search.

    Model: ``sigma_t^2 = omega + alpha * r_{t-1}^2 + beta * sigma_{t-1}^2``.
    ``omega`` is set by method of moments (unconditional variance
    ``omega / (1 - alpha - beta)`` equals the sample variance), and
    (alpha, beta) are chosen on a small grid by Gaussian log-likelihood
    (persistence ``alpha + beta`` is capped below 0.999).  Returns
    ``{'omega', 'alpha', 'beta', 'loglik', 'sigma2'}`` where ``sigma2`` is
    the fitted conditional variance series (same length as ``returns``,
    seeded on the sample variance).
    """
    rets = [float(r) for r in returns]
    n = len(rets)
    if n < 10:
        raise ValueError("need at least 10 returns to fit GARCH")
    var = statistics.pvariance(rets)
    if var <= 0:
        raise ValueError("returns have zero variance")
    best = None
    for alpha in grid_alpha:
        for beta in grid_beta:
            if alpha + beta >= 0.999 or alpha <= 0 or beta < 0:
                continue
            omega = var * (1.0 - alpha - beta)
            sigma2 = [var] * n
            ll = 0.0
            for t in range(1, n):
                sigma2[t] = omega + alpha * rets[t - 1] ** 2 \
                    + beta * sigma2[t - 1]
                s2 = max(sigma2[t], 1e-12)
                ll += -0.5 * (math.log(2 * math.pi * s2)
                              + rets[t] ** 2 / s2)
            if best is None or ll > best["loglik"]:
                best = {"omega": omega, "alpha": alpha, "beta": beta,
                        "loglik": ll, "sigma2": sigma2}
    if best is None:
        raise ValueError("no valid (alpha, beta) grid point")
    return best


def garch_forecast(fit, last_return, horizon=1):
    """One-step (or ``horizon``-step) ahead GARCH(1,1) variance forecast.

    ``fit`` is the dict from ``garch_fit``; ``last_return`` is the most
    recent log return and the last fitted variance is the starting point.
    The forecast converges toward the unconditional variance
    ``omega / (1 - alpha - beta)`` as the horizon grows.  Returns the
    forecasted *variance* (per-period, same units as the returns).
    """
    omega = fit["omega"]
    alpha = fit["alpha"]
    beta = fit["beta"]
    sigma2 = fit["sigma2"][-1]
    r2 = last_return ** 2
    for _ in range(horizon):
        sigma2 = omega + alpha * r2 + beta * sigma2
        r2 = sigma2  # E[r^2] one step out is the forecasted variance
    return sigma2


def ewma_volatility(returns, lam=0.94):
    """EWMA (RiskMetrics-style) conditional variance series, seeded on the
    sample variance.  Returns a list the same length as ``returns``."""
    rets = [float(r) for r in returns]
    if not rets:
        raise ValueError("returns is empty")
    var = statistics.pvariance(rets)
    out = [var] * len(rets)
    for t in range(1, len(rets)):
        out[t] = lam * out[t - 1] + (1 - lam) * rets[t - 1] ** 2
    return out


def forecast_volatility(closes, method="garch"):
    """Forecast the next-period volatility (std of log returns) from a
    price series.  ``method`` is ``'garch'`` or ``'ewma'``.  Returns a
    float (per-period std, not annualised)."""
    closes = [float(c) for c in closes]
    if len(closes) < 11:
        raise ValueError("need at least 11 closes")
    rets = _log_returns(closes)
    if method == "garch":
        fit = garch_fit(rets)
        return math.sqrt(max(garch_forecast(fit, rets[-1]), 0.0))
    if method == "ewma":
        return math.sqrt(max(ewma_volatility(rets)[-1], 0.0))
    raise ValueError(f"unknown method: {method!r} (garch|ewma)")


# ---------------------------------------------------------------- regimes

def detect_regimes(ohlc, adx_period=14, adx_threshold=25.0,
                   atr_period=14, atr_lookback=63, vol_period=20):
    """Per-bar regime labels from price data: 'trend', 'range' or
    'high-vol'.  A bar is 'high-vol' when its ATR percentile (over the
    last ``atr_lookback`` bars) is >= 0.75; otherwise 'trend' when ADX >=
    ``adx_threshold`` and 'range' below it.  Returns a list of labels
    (``None`` during warm-up).  ``ohlc`` needs high/low/close lists."""
    highs = [float(v) for v in ohlc["high"]]
    lows = [float(v) for v in ohlc["low"]]
    closes = [float(v) for v in ohlc["close"]]
    a = adx(highs, lows, closes, adx_period)["adx"]
    at = atr(highs, lows, closes, atr_period)
    vreg = volatility_regime(at, atr_lookback)["regime"]
    out = []
    for i in range(len(closes)):
        if vreg[i] == "high":
            out.append("high-vol")
        elif a[i] is None:
            out.append(None)
        elif a[i] >= adx_threshold:
            out.append("trend")
        else:
            out.append("range")
    return out


def regime_persistence(regimes):
    """2-state regime persistence from a label list (``None`` entries are
    skipped).  Returns ``{'states', 'counts', 'probabilities',
    'persistence'}`` where ``counts`` maps ``(from, to)`` -> count,
    ``probabilities`` maps ``(from, to)`` -> P(to | from), and
    ``persistence`` maps each state -> P(stay in that state)."""
    seq = [r for r in regimes if r is not None]
    states = sorted(set(seq))
    counts = {}
    for a, b in zip(seq, seq[1:]):
        counts[(a, b)] = counts.get((a, b), 0) + 1
    probs = {}
    persist = {}
    for s in states:
        total = sum(c for (a, _), c in counts.items() if a == s)
        for t in states:
            probs[(s, t)] = (counts.get((s, t), 0) / total) if total else 0.0
        persist[s] = probs[(s, s)]
    return {"states": states, "counts": counts,
            "probabilities": probs, "persistence": persist}


# ---------------------------------------------------------------- sizing

def kelly_fraction(win_prob, win_loss_ratio, fraction=1.0, cap=0.25):
    """Kelly fraction for a bet with win probability ``win_prob`` and
    payoff ratio ``win_loss_ratio`` (average win / average loss).

    Full Kelly: ``f* = p - (1 - p) / b``.  ``fraction`` scales it
    (0.5 = half-Kelly); the result is floored at 0 and capped at ``cap``.
    """
    p = float(win_prob)
    b = float(win_loss_ratio)
    if not (0.0 <= p <= 1.0):
        raise ValueError("win_prob must be in [0, 1]")
    if b <= 0:
        raise ValueError("win_loss_ratio must be > 0")
    f = p - (1.0 - p) / b
    f = max(0.0, f) * float(fraction)
    return min(f, float(cap))


def risk_of_ruin(win_prob, win_loss_ratio, risk_fraction,
                 bankroll_units=None):
    """Probability of ruin (gambler's ruin) for repeated bets risking
    ``risk_fraction`` of the bankroll per trade.

    Standard approximation: with win probability ``p``, payoff ratio ``b``
    (win = ``b`` units per unit risked) and ``q = 1 - p``, the edge per
    unit risked is ``edge = p * b - q`` and, for a bankroll of ``N``
    betting units, ``P(ruin) = ((1 - edge) / (1 + edge)) ** N``.
    ``N`` defaults to ``1 / risk_fraction`` (the bankroll measured in
    units of one bet); pass ``bankroll_units`` to override.  With no edge
    (edge <= 0) ruin is certain (1.0).
    """
    p = float(win_prob)
    b = float(win_loss_ratio)
    f = float(risk_fraction)
    if not (0.0 <= p <= 1.0):
        raise ValueError("win_prob must be in [0, 1]")
    if b <= 0 or f <= 0:
        raise ValueError("win_loss_ratio and risk_fraction must be > 0")
    edge = p * b - (1.0 - p)
    if edge <= 0:
        return 1.0
    if edge >= 1.0:
        return 0.0
    n_units = float(bankroll_units) if bankroll_units else 1.0 / f
    return ((1.0 - edge) / (1.0 + edge)) ** n_units


# ---------------------------------------------------------------- mean reversion

def ou_half_life(series):
    """Half-life (in bars) of an Ornstein-Uhlenbeck process fitted to a
    price/spread series: regress ``delta`` on the lagged level,
    ``delta_t = theta * (mu - x_{t-1}) + eps``; equivalently
    ``delta_t = a + lam * x_{t-1}`` with ``lam < 0``.  Half-life is
    ``-ln(2) / lam``.  Returns ``None`` when ``lam >= 0`` (no mean
    reversion).  Also returned as ``{'half_life', 'lambda', 'mu'}`` by
    ``ou_half_life_detail`` — this function returns just the float/None.
    """
    detail = ou_half_life_detail(series)
    return detail["half_life"]


def ou_half_life_detail(series):
    """Same OU fit as ``ou_half_life`` but returns the full detail dict
    ``{'half_life', 'lambda', 'mu'}``."""
    x = [float(v) for v in series]
    n = len(x)
    if n < 10:
        raise ValueError("need at least 10 observations")
    xs = x[:-1]
    ys = [x[i] - x[i - 1] for i in range(1, n)]
    mx = sum(xs) / len(xs)
    my = sum(ys) / len(ys)
    sxx = sum((v - mx) ** 2 for v in xs)
    if sxx == 0:
        return {"half_life": None, "lambda": 0.0, "mu": mx}
    lam = sum((a - mx) * (b - my) for a, b in zip(xs, ys)) / sxx
    a = my - lam * mx
    mu = -a / lam if lam != 0 else mx
    half = -math.log(2) / lam if lam < 0 else None
    return {"half_life": half, "lambda": lam, "mu": mu}
