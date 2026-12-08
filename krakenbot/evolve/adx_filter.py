def adx(highs, lows, closes, period):
    n = len(closes)
    if len(highs) != n or len(lows) != n:
        raise ValueError("length mismatch")
    if n < 2 * period:
        return [None] * n
    tr = [0.0] * n
    plus_dm = [0.0] * n
    minus_dm = [0.0] * n
    for i in range(1, n):
        h, l, c, ph, pl, pc = highs[i], lows[i], closes[i], highs[i-1], lows[i-1], closes[i-1]
        tr[i] = max(h - l, abs(h - pc), abs(l - pc))
        up = h - ph
        down = pl - l
        if up > down and up > 0:
            plus_dm[i] = up
        if down > up and down > 0:
            minus_dm[i] = down
    atr = [0.0] * n
    atr[period] = sum(tr[1:period+1]) / period
    for i in range(period+1, n):
        atr[i] = (atr[i-1] * (period-1) + tr[i]) / period
    di_plus = [0.0] * n
    di_minus = [0.0] * n
    dx = [0.0] * n
    for i in range(period, n):
        if atr[i] == 0:
            di_plus[i] = 0.0
            di_minus[i] = 0.0
            dx[i] = 0.0
        else:
            di_plus[i] = 100 * plus_dm[i] / atr[i]
            di_minus[i] = 100 * minus_dm[i] / atr[i]
            d = abs(di_plus[i] - di_minus[i])
            s = di_plus[i] + di_minus[i]
            dx[i] = 100 * d / s if s != 0 else 0.0
    adx_vals = [None] * n
    adx_vals[2*period-1] = sum(dx[period:2*period]) / period
    for i in range(2*period, n):
        adx_vals[i] = (adx_vals[i-1] * (period-1) + dx[i]) / period
    return adx_vals

def adx_filter(highs, lows, closes, period, threshold=25.0):
    adx_vals = adx(highs, lows, closes, period)
    return [False if v is None else v >= threshold for v in adx_vals]

if __name__ == "__main__":
    flat = [10]*30
    a = adx(flat, flat, flat, 14)
    assert a[-1] == 0.0
    trend_c = [100+i for i in range(40)]
    trend_h = [c+0.5 for c in trend_c]
    trend_l = [c-0.5 for c in trend_c]
    a2 = adx(trend_h, trend_l, trend_c, 14)
    assert a2[-1] > 50
    try:
        adx([1,2], [1,2], [1,2,3], 14)
        assert False
    except ValueError:
        pass
    print("PASS")
