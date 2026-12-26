"""Technical indicators computed from OHLC rows already fetched by the bot.

All functions are pure Python (no numpy). OHLC rows follow Kraken's layout:
[ts, open, high, low, close, vwap, volume, count]. If high/low are missing
or inverted they are repaired from close so synthetic test bars still work.

Defaults: RSI(14), MACD(12,26,9), EMA 9/21, ATR(14), Bollinger(20, 2) %B,
realized vol over 20 log returns. Returns None for a field when there is
not enough data; `compute()` never raises on short or flat series.
"""

from __future__ import annotations

import math
import statistics

RSI_PERIOD = 14
MACD_FAST, MACD_SLOW, MACD_SIGNAL = 12, 26, 9
EMA_FAST, EMA_SLOW = 9, 21
ATR_PERIOD = 14
BB_PERIOD, BB_K = 20, 2.0
RVOL_PERIOD = 20


def _closes(rows):
    return [float(r[4]) for r in rows]


def _hloc(row, prev_close=None):
    close = float(row[4])
    try:
        high, low = float(row[2]), float(row[3])
    except (TypeError, ValueError, IndexError):
        high = low = close
    if high <= 0 or low <= 0 or high < low:
        high = low = close
    if high < close:
        high = close
    if low > close:
        low = close
    if prev_close is not None:
        if high < prev_close:
            high = prev_close
        if low > prev_close:
            low = prev_close
    return high, low, close


def ema(values, span):
    """EMA with SMA seed. Same length as `values`; leading entries are None."""
    if span < 1 or len(values) < span:
        return [None] * len(values)
    alpha = 2.0 / (span + 1)
    out = [None] * (span - 1)
    seed = sum(values[:span]) / float(span)
    out.append(seed)
    for x in values[span:]:
        seed = alpha * x + (1.0 - alpha) * seed
        out.append(seed)
    return out


def last_ema(values, span):
    series = ema(values, span)
    return series[-1] if series else None


def rsi(closes, period=RSI_PERIOD):
    """Wilder RSI of the last close, or None if not enough bars."""
    if period < 1 or len(closes) < period + 1:
        return None
    gains, losses = [], []
    for i in range(1, len(closes)):
        ch = closes[i] - closes[i - 1]
        gains.append(ch if ch > 0 else 0.0)
        losses.append(-ch if ch < 0 else 0.0)
    avg_g = sum(gains[:period]) / period
    avg_l = sum(losses[:period]) / period
    for i in range(period, len(gains)):
        avg_g = (avg_g * (period - 1) + gains[i]) / period
        avg_l = (avg_l * (period - 1) + losses[i]) / period
    if avg_l == 0.0:
        return 100.0 if avg_g > 0.0 else 50.0
    if avg_g == 0.0:
        return 0.0
    rs = avg_g / avg_l
    return 100.0 - 100.0 / (1.0 + rs)


def macd(closes, fast=MACD_FAST, slow=MACD_SLOW, signal=MACD_SIGNAL):
    """Return (macd, signal, hist) at the last bar, or (None, None, None)."""
    if len(closes) < slow + signal - 1:
        return None, None, None
    e_fast, e_slow = ema(closes, fast), ema(closes, slow)
    line = []
    idx = []
    for i, (a, b) in enumerate(zip(e_fast, e_slow)):
        if a is None or b is None:
            continue
        line.append(a - b)
        idx.append(i)
    sig_series = ema(line, signal)
    if not sig_series or sig_series[-1] is None:
        return None, None, None
    macd_last, sig_last = line[-1], sig_series[-1]
    return macd_last, sig_last, macd_last - sig_last


def ema_crossover(closes, fast=EMA_FAST, slow=EMA_SLOW):
    """Return (ema_fast, ema_slow, side) with side in {-1, 0, 1} or Nones."""
    a, b = last_ema(closes, fast), last_ema(closes, slow)
    if a is None or b is None:
        return None, None, None
    if a > b:
        side = 1
    elif a < b:
        side = -1
    else:
        side = 0
    return a, b, side


def atr(rows, period=ATR_PERIOD):
    """Wilder ATR of the last bar, or None."""
    if len(rows) < period + 1:
        return None
    trs = []
    prev = float(rows[0][4])
    for row in rows[1:]:
        high, low, close = _hloc(row, prev)
        trs.append(max(high - low, abs(high - prev), abs(low - prev)))
        prev = close
    if len(trs) < period:
        return None
    val = sum(trs[:period]) / period
    for tr in trs[period:]:
        val = (val * (period - 1) + tr) / period
    return val


def bollinger_pct_b(closes, period=BB_PERIOD, k=BB_K):
    """Bollinger %B = (price - lower) / (upper - lower). 0.5 on a flat band."""
    if len(closes) < period:
        return None
    win = closes[-period:]
    mean = statistics.mean(win)
    sd = statistics.pstdev(win)
    upper, lower = mean + k * sd, mean - k * sd
    if upper <= lower:
        return 0.5
    return (closes[-1] - lower) / (upper - lower)


def realized_vol(closes, period=RVOL_PERIOD):
    """Population stdev of the last `period` log returns (per-bar, not annualized)."""
    if len(closes) < period + 1:
        return None
    rets = []
    for i in range(len(closes) - period, len(closes)):
        prev, cur = closes[i - 1], closes[i]
        if prev <= 0 or cur <= 0:
            return None
        rets.append(math.log(cur / prev))
    if not rets:
        return None
    return statistics.pstdev(rets)


def compute(rows):
    """Snapshot of every indicator at the last bar. Missing fields are None."""
    if not rows:
        return {}
    closes = _closes(rows)
    price = closes[-1] if closes else None
    macd_line, macd_sig, macd_hist = macd(closes)
    ema9, ema21, side = ema_crossover(closes)
    atr_val = atr(rows)
    atr_pct = (atr_val / price) if atr_val is not None and price else None
    return {
        "price": price,
        "rsi": rsi(closes),
        "macd": macd_line,
        "macd_signal": macd_sig,
        "macd_hist": macd_hist,
        "ema9": ema9,
        "ema21": ema21,
        "ema_cross": side,
        "atr": atr_val,
        "atr_pct": atr_pct,
        "percent_b": bollinger_pct_b(closes),
        "rvol": realized_vol(closes),
    }


def compute_series(rows):
    """compute() snapshot at every prefix, in linear time.

    For each index i, the dict equals compute(rows[:i+1]). Used by the evolve
    backtest so TA genomes are not O(n^2) per evaluation.
    """
    n = len(rows)
    if n == 0:
        return []
    closes = _closes(rows)

    rsi_s = [None] * n
    period = RSI_PERIOD
    if n >= period + 1:
        gains = [0.0] * n
        losses = [0.0] * n
        for i in range(1, n):
            ch = closes[i] - closes[i - 1]
            gains[i] = ch if ch > 0 else 0.0
            losses[i] = -ch if ch < 0 else 0.0
        avg_g = sum(gains[1:period + 1]) / period
        avg_l = sum(losses[1:period + 1]) / period

        def _rsi(ag, al):
            if al == 0.0:
                return 100.0 if ag > 0.0 else 50.0
            if ag == 0.0:
                return 0.0
            return 100.0 - 100.0 / (1.0 + ag / al)

        rsi_s[period] = _rsi(avg_g, avg_l)
        for i in range(period + 1, n):
            avg_g = (avg_g * (period - 1) + gains[i]) / period
            avg_l = (avg_l * (period - 1) + losses[i]) / period
            rsi_s[i] = _rsi(avg_g, avg_l)

    ema9_raw = ema(closes, EMA_FAST)
    ema21_raw = ema(closes, EMA_SLOW)
    ema9 = [None] * n
    ema21 = [None] * n
    side_s = [None] * n
    for i in range(n):
        a, b = ema9_raw[i], ema21_raw[i]
        # ema_crossover returns (None, None, None) until BOTH spans are ready.
        if a is None or b is None:
            continue
        ema9[i], ema21[i] = a, b
        side_s[i] = 1 if a > b else (-1 if a < b else 0)

    macd_line_s = [None] * n
    macd_sig_s = [None] * n
    macd_hist_s = [None] * n
    e_fast, e_slow = ema(closes, MACD_FAST), ema(closes, MACD_SLOW)
    line, line_idx = [], []
    for i in range(n):
        a, b = e_fast[i], e_slow[i]
        if a is None or b is None:
            continue
        line.append(a - b)
        line_idx.append(i)
    sig_series = ema(line, MACD_SIGNAL) if line else []
    for j, i in enumerate(line_idx):
        sig = sig_series[j] if j < len(sig_series) else None
        if sig is None:
            # macd() returns (None, None, None) until the signal EMA is ready.
            continue
        macd_line_s[i] = line[j]
        macd_sig_s[i] = sig
        macd_hist_s[i] = line[j] - sig

    atr_s = [None] * n
    atr_period = ATR_PERIOD
    if n >= atr_period + 1:
        trs = []
        prev = float(rows[0][4])
        for row in rows[1:]:
            high, low, close = _hloc(row, prev)
            trs.append(max(high - low, abs(high - prev), abs(low - prev)))
            prev = close
        val = sum(trs[:atr_period]) / atr_period
        atr_s[atr_period] = val
        for i in range(atr_period + 1, n):
            val = (val * (atr_period - 1) + trs[i - 1]) / atr_period
            atr_s[i] = val

    pct_b = [None] * n
    for i in range(BB_PERIOD - 1, n):
        win = closes[i + 1 - BB_PERIOD:i + 1]
        mean = statistics.mean(win)
        sd = statistics.pstdev(win)
        upper, lower = mean + BB_K * sd, mean - BB_K * sd
        if upper <= lower:
            pct_b[i] = 0.5
        else:
            pct_b[i] = (closes[i] - lower) / (upper - lower)

    rvol_s = [None] * n
    for i in range(RVOL_PERIOD, n):
        rets = []
        ok = True
        for j in range(i - RVOL_PERIOD + 1, i + 1):
            prev, cur = closes[j - 1], closes[j]
            if prev <= 0 or cur <= 0:
                ok = False
                break
            rets.append(math.log(cur / prev))
        rvol_s[i] = statistics.pstdev(rets) if ok and rets else None

    out = []
    for i in range(n):
        price = closes[i]
        atr_val = atr_s[i]
        atr_pct = (atr_val / price) if atr_val is not None and price else None
        out.append({
            "price": price,
            "rsi": rsi_s[i],
            "macd": macd_line_s[i],
            "macd_signal": macd_sig_s[i],
            "macd_hist": macd_hist_s[i],
            "ema9": ema9[i],
            "ema21": ema21[i],
            "ema_cross": side_s[i],
            "atr": atr_val,
            "atr_pct": atr_pct,
            "percent_b": pct_b[i],
            "rvol": rvol_s[i],
        })
    return out


def flags(ind, fng_value=50):
    """Boolean long-bias flags used by shadow scoring and (zero-weight) genes."""
    rsi_v = ind.get("rsi")
    hist = ind.get("macd_hist")
    macd_line, macd_sig = ind.get("macd"), ind.get("macd_signal")
    atr_pct = ind.get("atr_pct")
    pct_b = ind.get("percent_b")
    rvol = ind.get("rvol")
    try:
        fv = float(fng_value)
    except (TypeError, ValueError):
        fv = 50.0
    return {
        "rsi": rsi_v is not None and 20.0 <= rsi_v <= 40.0,
        "macd": macd_line is not None and macd_sig is not None and macd_line > macd_sig and (hist or 0) > 0,
        "ema_cross": ind.get("ema_cross") == 1,
        "atr": atr_pct is not None and 0.001 <= atr_pct <= 0.03,
        "bbands": pct_b is not None and pct_b <= 0.25,
        "rvol": rvol is not None and 0.0004 <= rvol <= 0.008,
        "fng": fv <= 40.0,
    }
