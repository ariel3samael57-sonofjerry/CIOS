"""Technical indicators — pure stdlib, pure functions.

Every function takes plain Python lists of floats and returns lists of the
same length (``None`` where the indicator is undefined — warm-up bars) or a
small dict of such lists.  No look-ahead: the value at index ``i`` uses only
data up to ``i``.

Conventions
-----------
* ``sma``/``wma``/``bollinger``/etc. return ``None`` for the first
  ``period - 1`` bars.
* ``ema`` seeds on the first value (``ema[0] == closes[0]``) and is defined
  from bar 0.  This matches the forex arm's ``strategy.ema`` exactly, so the
  H4 EMA-crossover backtest reproduces.
* ``atr``/``rsi``/``adx`` use Wilder smoothing; the first smoothed value is
  the plain mean of the first ``period`` values and lands at index
  ``period - 1``.
* Bollinger / z-score / historical-volatility use the *population* standard
  deviation (``statistics.pstdev``); rolling correlation uses the sample
  definition via Pearson on the window (identical either way for correlation).
"""

import math
import statistics

__all__ = [
    "sma", "ema", "wma", "macd", "adx", "ichimoku", "parabolic_sar",
    "rsi", "stochastic", "williams_r", "roc", "cci",
    "bollinger", "atr", "keltner", "donchian", "historical_volatility",
    "obv", "vwap", "accumulation_distribution",
    "fibonacci_retracements", "pivot_points",
    "rolling_correlation", "cointegration", "zscore",
    "volatility_regime", "trend_vs_range", "hurst",
]


def _check(values, period, name="values"):
    if period < 1:
        raise ValueError("period must be >= 1")
    if len(values) < 1:
        raise ValueError(f"{name} is empty")
    return [float(v) for v in values]


# ---------------------------------------------------------------- trend

def sma(values, period):
    """Simple moving average. ``None`` for the first ``period - 1`` bars."""
    vals = _check(values, period)
    out = [None] * len(vals)
    window = sum(vals[:period])
    for i in range(period - 1, len(vals)):
        if i >= period:
            window += vals[i] - vals[i - period]
        out[i] = window / period
    return out


def ema(values, period):
    """Exponential moving average, seeded on the first value.

    ``k = 2 / (period + 1)``; defined from bar 0.  Matches the forex arm's
    ``strategy.ema`` exactly.
    """
    vals = _check(values, period)
    k = 2.0 / (period + 1)
    out = []
    s = None
    for v in vals:
        s = v if s is None else v * k + s * (1.0 - k)
        out.append(s)
    return out


def wma(values, period):
    """Weighted moving average, linear weights 1..period (newest heaviest)."""
    vals = _check(values, period)
    out = [None] * len(vals)
    denom = period * (period + 1) / 2.0
    for i in range(period - 1, len(vals)):
        window = vals[i - period + 1:i + 1]
        out[i] = sum(w * v for w, v in zip(range(1, period + 1), window)) / denom
    return out


def macd(closes, fast=12, slow=26, signal=9):
    """MACD. Returns ``{'macd', 'signal', 'histogram'}``.

    The MACD line is defined from bar 0 (EMAs are seeded); the signal line
    is an EMA of the MACD line and is ``None`` for its first ``signal - 1``
    bars (it is seeded on the first MACD value, so in practice only the
    first ``signal - 1`` entries are ``None`` because the EMA itself needs
    ``signal`` values to be meaningful — we return ``None`` until then).
    """
    closes = _check(closes, 1)
    ef = ema(closes, fast)
    es = ema(closes, slow)
    line = [a - b for a, b in zip(ef, es)]
    sig_full = ema(line, signal)
    sig = [None] * len(line)
    hist = [None] * len(line)
    for i in range(signal - 1, len(line)):
        sig[i] = sig_full[i]
        hist[i] = line[i] - sig[i]
    return {"macd": line, "signal": sig, "histogram": hist}


def _true_range(highs, lows, closes):
    tr = [0.0] * len(closes)
    for i in range(len(closes)):
        if i == 0:
            tr[i] = highs[i] - lows[i]
        else:
            tr[i] = max(highs[i] - lows[i],
                        abs(highs[i] - closes[i - 1]),
                        abs(lows[i] - closes[i - 1]))
    return tr


def _wilder(values, period, start):
    """Wilder smoothing. ``values`` holds raw per-bar values; the first
    smoothed value is the mean of ``values[start:start + period]`` and lands
    at index ``start + period - 1``.  Returns a list with ``None`` before."""
    out = [None] * len(values)
    first = start + period - 1
    if first >= len(values):
        return out
    s = sum(values[start:first + 1]) / period
    out[first] = s
    for i in range(first + 1, len(values)):
        s = s - s / period + values[i] / period
        out[i] = s
    return out


def adx(highs, lows, closes, period=14):
    """ADX with +DI / -DI (Wilder). Returns ``{'adx','plus_di','minus_di'}``.

    +DI/-DI are defined from index ``period - 1``; ADX (Wilder-smoothed DX)
    from index ``2 * period - 2``.
    """
    highs = _check(highs, period, "highs")
    lows = _check(lows, period, "lows")
    closes = _check(closes, period, "closes")
    n = len(closes)
    tr = _true_range(highs, lows, closes)
    pdm = [0.0] * n
    mdm = [0.0] * n
    for i in range(1, n):
        up = highs[i] - highs[i - 1]
        dn = lows[i - 1] - lows[i]
        pdm[i] = up if (up > dn and up > 0) else 0.0
        mdm[i] = dn if (dn > up and dn > 0) else 0.0
    str_ = _wilder(tr, period, 0)
    sp = _wilder(pdm, period, 0)
    sm = _wilder(mdm, period, 0)
    pdi = [None] * n
    mdi = [None] * n
    dx = [None] * n
    for i in range(period - 1, n):
        if str_[i] and str_[i] != 0:
            pdi[i] = 100.0 * sp[i] / str_[i]
            mdi[i] = 100.0 * sm[i] / str_[i]
            denom = pdi[i] + mdi[i]
            dx[i] = 100.0 * abs(pdi[i] - mdi[i]) / denom if denom != 0 else 0.0
    adx_out = [None] * n
    first = 2 * period - 2
    if first < n:
        vals = [dx[i] for i in range(period - 1, first + 1)]
        s = sum(vals) / period
        adx_out[first] = s
        for i in range(first + 1, n):
            s = s - s / period + dx[i] / period
            adx_out[i] = s
    return {"adx": adx_out, "plus_di": pdi, "minus_di": mdi}


def ichimoku(highs, lows, closes, tenkan=9, kijun=26, senkou_b=52,
             displacement=26):
    """Ichimoku Kinko Hyo. Returns ``{'tenkan','kijun','senkou_a',
    'senkou_b','chikou'}``.

    Senkou A/B and Chikou are returned at their *plotted* positions: the
    value at bar ``i`` is the cloud/chikou value the chart shows at bar
    ``i`` (computed from data up to ``i - displacement``), so there is no
    look-ahead.  Senkou A at bar ``i`` = (tenkan + kijun)/2 as of bar
    ``i - displacement``; Chikou at bar ``i`` = close of bar
    ``i - displacement``.
    """
    highs = _check(highs, 1, "highs")
    lows = _check(lows, 1, "lows")
    closes = _check(closes, 1, "closes")
    n = len(closes)

    def _mid(period):
        out = [None] * n
        for i in range(period - 1, n):
            out[i] = (max(highs[i - period + 1:i + 1])
                      + min(lows[i - period + 1:i + 1])) / 2.0
        return out

    ten = _mid(tenkan)
    kij = _mid(kijun)
    sb_raw = _mid(senkou_b)
    sa = [None] * n
    sb = [None] * n
    chikou = [None] * n
    for i in range(n):
        j = i - displacement
        if j >= 0:
            if ten[j] is not None and kij[j] is not None:
                sa[i] = (ten[j] + kij[j]) / 2.0
            sb[i] = sb_raw[j]
            chikou[i] = closes[j]
    return {"tenkan": ten, "kijun": kij, "senkou_a": sa,
            "senkou_b": sb, "chikou": chikou}


def parabolic_sar(highs, lows, closes, step=0.02, max_af=0.20):
    """Parabolic SAR. Defined from bar 0 (initial SAR = extreme of bar 0)."""
    highs = _check(highs, 1, "highs")
    lows = _check(lows, 1, "lows")
    closes = _check(closes, 1, "closes")
    n = len(closes)
    if n < 2:
        return [lows[0]] * n
    up = closes[1] >= closes[0]
    sar = [0.0] * n
    sar[0] = lows[0] if up else highs[0]
    ep = highs[0] if up else lows[0]
    af = step
    for i in range(1, n):
        sar[i] = sar[i - 1] + af * (ep - sar[i - 1])
        if up:
            sar[i] = min(sar[i], lows[i - 1])
            if i >= 2:
                sar[i] = min(sar[i], lows[i - 2])
            if lows[i] < sar[i]:
                up = False
                sar[i] = ep
                ep = lows[i]
                af = step
            else:
                if highs[i] > ep:
                    ep = highs[i]
                    af = min(af + step, max_af)
        else:
            sar[i] = max(sar[i], highs[i - 1])
            if i >= 2:
                sar[i] = max(sar[i], highs[i - 2])
            if highs[i] > sar[i]:
                up = True
                sar[i] = ep
                ep = highs[i]
                af = step
            else:
                if lows[i] < ep:
                    ep = lows[i]
                    af = min(af + step, max_af)
    return sar


# ---------------------------------------------------------------- momentum

def rsi(closes, period=14):
    """RSI (Wilder). ``None`` for the first ``period`` bars; the first
    defined value is at index ``period``."""
    closes = _check(closes, period)
    n = len(closes)
    out = [None] * n
    if n <= period:
        return out
    gains = [0.0] * n
    losses = [0.0] * n
    for i in range(1, n):
        ch = closes[i] - closes[i - 1]
        gains[i] = ch if ch > 0 else 0.0
        losses[i] = -ch if ch < 0 else 0.0
    avg_g = sum(gains[1:period + 1]) / period
    avg_l = sum(losses[1:period + 1]) / period
    out[period] = 100.0 if avg_l == 0 else 100.0 - 100.0 / (1.0 + avg_g / avg_l)
    for i in range(period + 1, n):
        avg_g = avg_g - avg_g / period + gains[i] / period
        avg_l = avg_l - avg_l / period + losses[i] / period
        out[i] = 100.0 if avg_l == 0 else 100.0 - 100.0 / (1.0 + avg_g / avg_l)
    return out


def stochastic(highs, lows, closes, k_period=14, d_period=3):
    """Stochastic oscillator. Returns ``{'k', 'd'}``; %K ``None`` for the
    first ``k_period - 1`` bars, %D ``None`` until ``d_period`` %K values
    exist."""
    highs = _check(highs, k_period, "highs")
    lows = _check(lows, k_period, "lows")
    closes = _check(closes, k_period, "closes")
    n = len(closes)
    k = [None] * n
    for i in range(k_period - 1, n):
        hi = max(highs[i - k_period + 1:i + 1])
        lo = min(lows[i - k_period + 1:i + 1])
        k[i] = 100.0 * (closes[i] - lo) / (hi - lo) if hi != lo else 50.0
    d = [None] * n
    first_d = k_period - 1 + d_period - 1
    for i in range(first_d, n):
        d[i] = sum(k[i - d_period + 1:i + 1]) / d_period
    return {"k": k, "d": d}


def williams_r(highs, lows, closes, period=14):
    """Williams %R (0 to -100). ``None`` for the first ``period - 1`` bars."""
    highs = _check(highs, period, "highs")
    lows = _check(lows, period, "lows")
    closes = _check(closes, period, "closes")
    n = len(closes)
    out = [None] * n
    for i in range(period - 1, n):
        hi = max(highs[i - period + 1:i + 1])
        lo = min(lows[i - period + 1:i + 1])
        out[i] = -100.0 * (hi - closes[i]) / (hi - lo) if hi != lo else 0.0
    return out


def roc(closes, period=12):
    """Rate of change, percent. ``None`` for the first ``period`` bars."""
    closes = _check(closes, period)
    out = [None] * len(closes)
    for i in range(period, len(closes)):
        out[i] = 100.0 * (closes[i] - closes[i - period]) / closes[i - period]
    return out


def cci(highs, lows, closes, period=20):
    """Commodity Channel Index. ``None`` for the first ``period - 1`` bars."""
    highs = _check(highs, period, "highs")
    lows = _check(lows, period, "lows")
    closes = _check(closes, period, "closes")
    n = len(closes)
    tp = [(h + l + c) / 3.0 for h, l, c in zip(highs, lows, closes)]
    out = [None] * n
    for i in range(period - 1, n):
        window = tp[i - period + 1:i + 1]
        mean = sum(window) / period
        md = sum(abs(v - mean) for v in window) / period
        out[i] = (tp[i] - mean) / (0.015 * md) if md != 0 else 0.0
    return out


# ---------------------------------------------------------------- volatility

def bollinger(closes, period=20, num_std=2.0):
    """Bollinger Bands. Returns ``{'middle','upper','lower'}`` (population
    std). ``None`` for the first ``period - 1`` bars."""
    closes = _check(closes, period)
    n = len(closes)
    mid = [None] * n
    upper = [None] * n
    lower = [None] * n
    for i in range(period - 1, n):
        window = closes[i - period + 1:i + 1]
        m = sum(window) / period
        sd = statistics.pstdev(window)
        mid[i] = m
        upper[i] = m + num_std * sd
        lower[i] = m - num_std * sd
    return {"middle": mid, "upper": upper, "lower": lower}


def atr(highs, lows, closes, period=14):
    """Average True Range (Wilder). First value at index ``period - 1``."""
    highs = _check(highs, period, "highs")
    lows = _check(lows, period, "lows")
    closes = _check(closes, period, "closes")
    tr = _true_range(highs, lows, closes)
    return _wilder(tr, period, 0)


def keltner(highs, lows, closes, period=20, atr_period=10, multiplier=2.0):
    """Keltner Channels. Returns ``{'middle','upper','lower'}``; middle is
    an EMA of closes, bands are middle +/- multiplier * ATR."""
    highs = _check(highs, period, "highs")
    lows = _check(lows, period, "lows")
    closes = _check(closes, period, "closes")
    mid = ema(closes, period)
    a = atr(highs, lows, closes, atr_period)
    upper = [None] * len(closes)
    lower = [None] * len(closes)
    for i in range(len(closes)):
        if a[i] is not None:
            upper[i] = mid[i] + multiplier * a[i]
            lower[i] = mid[i] - multiplier * a[i]
    return {"middle": mid, "upper": upper, "lower": lower}


def donchian(highs, lows, period=20):
    """Donchian Channels. Returns ``{'upper','lower','middle'}``; ``None``
    for the first ``period - 1`` bars."""
    highs = _check(highs, period, "highs")
    lows = _check(lows, period, "lows")
    n = len(highs)
    upper = [None] * n
    lower = [None] * n
    middle = [None] * n
    for i in range(period - 1, n):
        upper[i] = max(highs[i - period + 1:i + 1])
        lower[i] = min(lows[i - period + 1:i + 1])
        middle[i] = (upper[i] + lower[i]) / 2.0
    return {"upper": upper, "lower": lower, "middle": middle}


def _log_returns(closes):
    return [math.log(closes[i] / closes[i - 1]) for i in range(1, len(closes))]


def historical_volatility(closes, period=252, trading_days=252):
    """Annualised historical volatility: std of log returns over the last
    ``period`` returns, times ``sqrt(trading_days)``. ``None`` until
    ``period`` returns exist (index ``period``)."""
    closes = _check(closes, 1)
    rets = _log_returns(closes)
    out = [None] * len(closes)
    for i in range(period, len(closes)):
        window = rets[i - period:i]
        out[i] = statistics.pstdev(window) * math.sqrt(trading_days)
    return out


# ---------------------------------------------------------------- volume

def obv(closes, volumes):
    """On-Balance Volume. Defined from bar 0 (``obv[0] == volumes[0]``)."""
    closes = _check(closes, 1)
    volumes = _check(volumes, 1, "volumes")
    out = [0.0] * len(closes)
    out[0] = volumes[0]
    for i in range(1, len(closes)):
        if closes[i] > closes[i - 1]:
            out[i] = out[i - 1] + volumes[i]
        elif closes[i] < closes[i - 1]:
            out[i] = out[i - 1] - volumes[i]
        else:
            out[i] = out[i - 1]
    return out


def vwap(highs, lows, closes, volumes, period=None):
    """Volume-Weighted Average Price. With ``period=None`` it is cumulative
    from bar 0; with a period it is a rolling window (``None`` for the first
    ``period - 1`` bars)."""
    highs = _check(highs, 1, "highs")
    lows = _check(lows, 1, "lows")
    closes = _check(closes, 1, "closes")
    volumes = _check(volumes, 1, "volumes")
    n = len(closes)
    tp = [(h + l + c) / 3.0 for h, l, c in zip(highs, lows, closes)]
    out = [None] * n
    if period is None:
        cum_pv = 0.0
        cum_v = 0.0
        for i in range(n):
            cum_pv += tp[i] * volumes[i]
            cum_v += volumes[i]
            out[i] = cum_pv / cum_v if cum_v != 0 else tp[i]
    else:
        for i in range(period - 1, n):
            pv = sum(tp[j] * volumes[j] for j in range(i - period + 1, i + 1))
            vv = sum(volumes[i - period + 1:i + 1])
            out[i] = pv / vv if vv != 0 else tp[i]
    return out


def accumulation_distribution(highs, lows, closes, volumes):
    """Accumulation/Distribution line. Defined from bar 0."""
    highs = _check(highs, 1, "highs")
    lows = _check(lows, 1, "lows")
    closes = _check(closes, 1, "closes")
    volumes = _check(volumes, 1, "volumes")
    out = [0.0] * len(closes)
    total = 0.0
    for i in range(len(closes)):
        rng = highs[i] - lows[i]
        mfm = (((closes[i] - lows[i]) - (highs[i] - closes[i])) / rng
               if rng != 0 else 0.0)
        total += mfm * volumes[i]
        out[i] = total
    return out


# ---------------------------------------------------------------- support / resistance

def fibonacci_retracements(high, low):
    """Fibonacci retracement + extension levels for a swing high/low.

    Retracements are measured down from the high (23.6/38.2/50/61.8/78.6);
    extensions continue past the high (127.2/161.8 = low + ratio * range).
    Returns a flat dict keyed by level string, e.g. ``'38.2'``.
    """
    high = float(high)
    low = float(low)
    rng = high - low
    levels = {"0.0": high, "100.0": low}
    for ratio in (23.6, 38.2, 50.0, 61.8, 78.6):
        levels[f"{ratio}"] = high - (ratio / 100.0) * rng
    for ratio in (127.2, 161.8):
        levels[f"{ratio}"] = low + (ratio / 100.0) * rng
    return levels


def pivot_points(high, low, close):
    """Classic floor-trader pivots from one period's H/L/C."""
    high, low, close = float(high), float(low), float(close)
    p = (high + low + close) / 3.0
    return {
        "pivot": p,
        "r1": 2 * p - low, "s1": 2 * p - high,
        "r2": p + (high - low), "s2": p - (high - low),
        "r3": high + 2 * (p - low), "s3": low - 2 * (high - p),
    }


# ---------------------------------------------------------------- statistical

def rolling_correlation(x, y, period=20):
    """Rolling Pearson correlation. ``None`` for the first ``period - 1``
    bars; 0.0 when either window has zero variance."""
    x = _check(x, period, "x")
    y = _check(y, period, "y")
    n = len(x)
    out = [None] * n
    for i in range(period - 1, n):
        wx = x[i - period + 1:i + 1]
        wy = y[i - period + 1:i + 1]
        mx = sum(wx) / period
        my = sum(wy) / period
        cov = sum((a - mx) * (b - my) for a, b in zip(wx, wy))
        vx = sum((a - mx) ** 2 for a in wx)
        vy = sum((b - my) ** 2 for b in wy)
        out[i] = cov / math.sqrt(vx * vy) if vx > 0 and vy > 0 else 0.0
    return out


# MacKinnon (1991/2010) critical values for the Engle-Granger ADF test on
# residuals, no-trend case, 2 variables.  Buckets keyed by max sample size.
_EG_CRIT = [
    (50, {"1%": -4.12, "5%": -3.46, "10%": -3.13}),
    (100, {"1%": -4.01, "5%": -3.40, "10%": -3.09}),
    (200, {"1%": -3.96, "5%": -3.37, "10%": -3.07}),
    (float("inf"), {"1%": -3.90, "5%": -3.34, "10%": -3.04}),
]


def cointegration(x, y):
    """Engle-Granger cointegration test of two price series.

    OLS hedge ratio of ``y`` on ``x`` (``y = alpha + beta * x + u``), then
    an ADF-style test on the residuals ``u`` (regression of ``du`` on
    lagged ``u``, no intercept — residuals have zero mean by construction).
    Returns ``{'hedge_ratio', 'alpha', 'adf_statistic', 'critical_values',
    'cointegrated_5pct', 'half_life', 'residuals'}``.  ``half_life`` is the
    mean-reversion half-life of the residuals in bars (``None`` when the
    AR(1) coefficient is not in (0, 1)).
    """
    x = _check(x, 1, "x")
    y = _check(y, 1, "y")
    if len(x) != len(y):
        raise ValueError("x and y must have equal length")
    n = len(x)
    if n < 10:
        raise ValueError("need at least 10 observations")
    mx = sum(x) / n
    my = sum(y) / n
    var_x = sum((v - mx) ** 2 for v in x)
    if var_x == 0:
        raise ValueError("x has zero variance")
    cov = sum((a - mx) * (b - my) for a, b in zip(x, y))
    beta = cov / var_x
    alpha = my - beta * mx
    resid = [b - (alpha + beta * a) for a, b in zip(x, y)]
    # ADF regression: du_t = gamma * u_{t-1}
    xs = resid[:-1]
    ys = [resid[i] - resid[i - 1] for i in range(1, n)]
    sxx = sum(v * v for v in xs)
    gamma = sum(a * b for a, b in zip(xs, ys)) / sxx if sxx != 0 else 0.0
    ssr = sum((b - gamma * a) ** 2 for a, b in zip(xs, ys))
    dof = len(xs) - 1
    se = math.sqrt(ssr / dof / sxx) if dof > 0 and sxx != 0 else float("inf")
    adf = gamma / se if se not in (0, float("inf")) else 0.0
    crit = next(c for limit, c in _EG_CRIT if n <= limit)
    # AR(1) half-life of the residuals.  rho <= 0 means the residuals
    # revert immediately (white noise); rho >= 1 means non-stationary.
    sxy = sum(resid[i] * resid[i - 1] for i in range(1, n))
    sxx2 = sum(resid[i - 1] ** 2 for i in range(1, n))
    rho = sxy / sxx2 if sxx2 != 0 else 0.0
    if rho <= 0:
        half_life = 0.0
    elif rho < 1:
        half_life = -math.log(2) / math.log(rho)
    else:
        half_life = None
    return {
        "hedge_ratio": beta,
        "alpha": alpha,
        "adf_statistic": adf,
        "critical_values": dict(crit),
        "cointegrated_5pct": adf < crit["5%"],
        "half_life": half_life,
        "residuals": resid,
    }


def zscore(values, period=20):
    """Rolling z-score: (value - SMA) / population std. ``None`` for the
    first ``period - 1`` bars; 0.0 when the window std is 0."""
    vals = _check(values, period)
    out = [None] * len(vals)
    for i in range(period - 1, len(vals)):
        window = vals[i - period + 1:i + 1]
        m = sum(window) / period
        sd = statistics.pstdev(window)
        out[i] = (vals[i] - m) / sd if sd != 0 else 0.0
    return out


def volatility_regime(atr_values, period=63):
    """Volatility regime from the ATR percentile over the last ``period``
    ATR values. Returns ``{'percentile', 'regime'}``; regime is 'high'
    (>= 75th pct), 'low' (<= 25th pct) or 'normal'. ``None`` until
    ``period`` ATR values exist."""
    atr_values = list(atr_values)  # may contain None warm-up entries
    if not atr_values:
        raise ValueError("atr_values is empty")
    n = len(atr_values)
    pct = [None] * n
    reg = [None] * n
    for i in range(n):
        window = [v for v in atr_values[max(0, i - period + 1):i + 1]
                  if v is not None]
        if len(window) < period or atr_values[i] is None:
            continue
        below = sum(1 for v in window if v < atr_values[i])
        equal = sum(1 for v in window if v == atr_values[i])
        pct[i] = (below + 0.5 * equal) / len(window)
        reg[i] = "high" if pct[i] >= 0.75 else ("low" if pct[i] <= 0.25
                                                else "normal")
    return {"percentile": pct, "regime": reg}


def trend_vs_range(adx_values, threshold=25.0):
    """'trend' when ADX >= threshold, 'range' below it, ``None`` where ADX
    is ``None``."""
    return [None if v is None else ("trend" if v >= threshold else "range")
            for v in adx_values]


def hurst(values, min_window=10):
    """Hurst exponent by the rescaled-range (R/S) method, on log returns.

    Splits the log-return series into chunks of size ``n`` for a range of
    ``n``, averages R/S per chunk, and fits ``log(R/S) = H * log(n) + c``.
    H ~ 0.5: random walk (iid returns); H > 0.5: persistent / trending;
    H < 0.5: mean-reverting.  Raises ``ValueError`` when there are too
    few data points for at least 3 window sizes.
    """
    vals = _check(values, 1)
    if any(v <= 0 for v in vals):
        raise ValueError("hurst needs positive prices (log transform)")
    y = _log_returns(vals)
    n_total = len(y)
    max_window = n_total // 2
    if max_window < min_window:
        raise ValueError("series too short for Hurst estimation")
    # log-spaced window sizes
    sizes = set()
    steps = 12
    lo, hi = math.log(min_window), math.log(max_window)
    for k in range(steps + 1):
        sizes.add(max(min_window, min(max_window, int(round(math.exp(
            lo + (hi - lo) * k / steps))))))
    sizes = sorted(s for s in sizes if min_window <= s <= max_window)
    xs, ys = [], []
    for n in sizes:
        m = n_total // n
        if m < 2:
            continue
        rs_vals = []
        for c in range(m):
            chunk = y[c * n:(c + 1) * n]
            mean = sum(chunk) / n
            dev = [v - mean for v in chunk]
            cum = []
            s = 0.0
            for d in dev:
                s += d
                cum.append(s)
            r = max(cum) - min(cum)
            sd = statistics.pstdev(chunk)
            if sd > 0:
                rs_vals.append(r / sd)
        if rs_vals:
            xs.append(math.log(n))
            ys.append(math.log(sum(rs_vals) / len(rs_vals)))
    if len(xs) < 3:
        raise ValueError("too few usable window sizes for Hurst estimation")
    mx = sum(xs) / len(xs)
    my = sum(ys) / len(ys)
    denom = sum((v - mx) ** 2 for v in xs)
    return (sum((a - mx) * (b - my) for a, b in zip(xs, ys)) / denom
            if denom != 0 else 0.5)
