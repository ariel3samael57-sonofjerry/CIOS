import statistics
def ohlc(api,pair,interval):
    x=api.public('OHLC',{'pair':pair,'interval':interval}); k=next(k for k in x if k!='last')
    return x[k][-100:]
def feat(rows):
    if len(rows)<30:return {}
    c=[float(x[4]) for x in rows]; v=[float(x[6]) for x in rows]
    mean=statistics.mean(c[-20:]); sd=statistics.pstdev(c[-20:]) or 1e-12
    return {'price':c[-1],'ret':c[-1]/c[-2]-1,'mom':c[-1]/c[-12]-1,
            'z':(c[-1]-mean)/sd,'vr':v[-1]/(statistics.mean(v[-20:]) or 1e-12),
            'range':(max(c[-20:])-min(c[-20:]))/mean}


def spread_frac(row):
    """Best-bid/ask spread as a fraction of mid. None if the book is unusable."""
    if not row:
        return None
    try:
        ask = float(row["a"][0])
        bid = float(row["b"][0])
    except (KeyError, IndexError, TypeError, ValueError):
        return None
    mid = (ask + bid) / 2.0
    if mid <= 0 or ask < bid:
        return None
    return (ask - bid) / mid


def ticker_spreads(api, names):
    """One batched public Ticker call -> {pair: spread_frac or None}."""
    names = list(names or [])
    out = {n: None for n in names}
    if not names:
        return out
    tick = api.public("Ticker", {"pair": ",".join(names)}) or {}
    for n in names:
        row = tick.get(n)
        if row is None:
            # Kraken sometimes replies under the altname; accept either.
            for v in tick.values():
                if v is row:
                    break
        out[n] = spread_frac(tick.get(n))
    return out
