"""Systematic relationship study across all asset classes the bots watch.

PAPER ONLY -- pure analysis, no orders, no keys, no credentials, no
live-trading switch.  Pure stdlib (``math``, ``statistics``, ``json``,
``csv``, ``datetime``) so both paper arms can import it without
dependency risk.

What this module does
---------------------
* **Persistence first.**  Correlations over a single snapshot are
  meaningless, so every multi-asset snapshot is appended to a JSONL
  history file (``append_snapshot`` / ``load_history``) and the study
  only ever correlates accumulated history.  A pair with too few
  overlapping observations is reported ``insufficient data`` -- never
  a correlation computed from a handful of points.
* **Correlations** (full-sample and rolling, on log returns -- never
  on raw prices, where a shared trend manufactures a spurious
  correlation) and **correlation by regime** (reusing
  ``advanced.detect_regimes``: trend / range / high-vol).
* **Lead-lag** (cross-correlation at lags ``-max_lag..max_lag``),
  **cointegration** (Engle-Granger, reusing ``indicators.cointegration``),
  **beta / sensitivity** (OLS slope), and **contagion / shock
  propagation** (what happens in every other market after a sharp move
  in one, and how fast it spreads).
* **Relationship signals** with the standard strategy interface
  (``generate_signals(ohlc) -> list[int]`` of +1/-1/0, no look-ahead),
  registered into a strategy registry by
  ``register_relationship_strategies`` so the evolve loops can propose
  them and the false-positive gate in ``validate.py`` can test them
  like any other strategy.  Wiring them into the evolve loops is the
  wiring agent's job; this module only exposes the hook.
* **Re-runnable study.**  ``run_relationship_study`` produces a report
  dict; ``compare_studies`` diffs it against the previous stored
  report (strengthened / weakened / broken / flipped) so every run
  logs what changed.  ``run_relationship_study.py`` (next to this
  module) is the 6-hourly runner: persist a fresh snapshot, run the
  study on Kraken OHLC + the persisted snapshot history + free daily
  cross-asset series, compare, write the report.

Minimum-sample rules (defaults): 30 overlapping return observations
for a correlation / lead-lag / beta, 100 for a cointegration test,
5 shock events for a contagion read.  Anything below that is
``insufficient data`` in the report, with the ``n`` shown so the
reader can see how far short it fell.
"""

from __future__ import annotations

import csv
import datetime
import json
import math
import os
import statistics

try:  # package import: from botlib import relationships
    from .indicators import cointegration as _eg_cointegration
    from .indicators import rolling_correlation as _rolling_corr
    from .indicators import zscore as _zscore
    from .advanced import detect_regimes as _detect_regimes
except ImportError:  # direct import / script run: load via the package
    import sys
    _parent = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if _parent not in sys.path:
        sys.path.insert(0, _parent)
    from botlib.indicators import cointegration as _eg_cointegration
    from botlib.indicators import rolling_correlation as _rolling_corr
    from botlib.indicators import zscore as _zscore
    from botlib.advanced import detect_regimes as _detect_regimes

__all__ = [
    "MIN_OBS_CORR", "MIN_OBS_COINTEGRATION", "MIN_SHOCK_EVENTS",
    "append_snapshot", "load_history", "snapshot_prices",
    "load_kraken_history", "load_kraken_closes",
    "log_returns", "pearson", "rolling_correlation",
    "correlation_by_regime", "classify_regimes",
    "lead_lag", "cointegrated_pairs", "beta", "betas_vs_market",
    "shock_propagation",
    "lead_lag_signal", "spread_signal", "correlation_breakdown_signal",
    "lead_lag_strategy", "spread_strategy",
    "correlation_breakdown_strategy", "register_relationship_strategies",
    "run_relationship_study", "compare_studies",
    "RELATIONSHIP_STRATEGIES",
]

MIN_OBS_CORR = 30            # overlapping returns for corr / lead-lag / beta
MIN_OBS_COINTEGRATION = 100  # overlapping closes for Engle-Granger
MIN_SHOCK_EVENTS = 5         # shock bars before a contagion read is trusted


# ---------------------------------------------------------------------------
# small math helpers (pure stdlib)
# ---------------------------------------------------------------------------

def log_returns(closes):
    """Log returns of a close series (length n-1)."""
    closes = [float(c) for c in closes]
    if any(c <= 0 for c in closes):
        raise ValueError("log_returns needs positive prices")
    return [math.log(closes[i] / closes[i - 1])
            for i in range(1, len(closes))]


def pearson(xs, ys):
    """Pearson correlation, or None when undefined (n < 2 / zero var)."""
    if len(xs) != len(ys) or len(xs) < 2:
        return None
    n = len(xs)
    mx = sum(xs) / n
    my = sum(ys) / n
    cov = sum((a - mx) * (b - my) for a, b in zip(xs, ys))
    vx = sum((a - mx) ** 2 for a in xs)
    vy = sum((b - my) ** 2 for b in ys)
    if vx <= 0 or vy <= 0:
        return None
    return cov / math.sqrt(vx * vy)


def _ols(xs, ys):
    """OLS slope/intercept of y on x; returns (slope, intercept, r2)."""
    n = len(xs)
    mx = sum(xs) / n
    my = sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    if sxx == 0:
        return 0.0, my, 0.0
    slope = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx
    intercept = my - slope * mx
    ss_tot = sum((y - my) ** 2 for y in ys)
    ss_res = sum((y - (intercept + slope * x)) ** 2
                 for x, y in zip(xs, ys))
    r2 = 1.0 - ss_res / ss_tot if ss_tot > 0 else 0.0
    return slope, intercept, r2


def _align(a, b):
    """Drop index pairs where either side is None; return clean lists."""
    pairs = [(x, y) for x, y in zip(a, b)
             if x is not None and y is not None]
    return [p[0] for p in pairs], [p[1] for p in pairs]


def _insufficient(n, minimum):
    return {"status": "insufficient data", "n": n, "min_obs": minimum}


# ---------------------------------------------------------------------------
# persistence: snapshot history (JSONL, one snapshot per row)
# ---------------------------------------------------------------------------

def snapshot_prices(snapshot):
    """Extract {asset: price} from a snapshot.

    Accepts either the canonical row ``{"ts": ..., "prices": {...}}``
    or a raw ``datasources.fetch_all_free_snapshot()`` result
    (``{"generated_at": ..., "sources": {...}}``), from which the
    no-account price sources are pulled: CoinGecko crypto prices,
    Kraken BTC ticker, Coinbase BTC spot, Yahoo closes (S&P 500, gold,
    EUR/USD).  Sources that failed return nothing -- a missing asset
    is a gap, not a zero.
    """
    if not isinstance(snapshot, dict):
        return {}
    prices = snapshot.get("prices")
    if isinstance(prices, dict):
        return {str(k): float(v) for k, v in prices.items()
                if v is not None}
    out = {}
    sources = snapshot.get("sources") or {}
    cg = sources.get("coingecko") or {}
    for coin_id, row in (cg.get("data") or {}).items():
        if isinstance(row, dict):
            price = row.get("usd", row.get("price_usd"))
            if price is not None:
                out[coin_id.upper()] = float(price)
    kr = sources.get("kraken-btc") or {}
    if kr.get("last") is not None:
        out["BTC"] = float(kr["last"])
    cb = sources.get("coinbase-btc") or {}
    data = cb.get("data") or {}
    if data.get("amount") is not None:
        out.setdefault("BTC", float(data["amount"]))
    for key, asset in (("yahoo-sp500", "SP500"),
                       ("yahoo-gold", "GOLD"),
                       ("yahoo-eurusd", "EURUSD")):
        src = sources.get(key) or {}
        data = src.get("data") or {}
        if data.get("last_price") is not None:
            out[asset] = float(data["last_price"])
    return out


def _snapshot_ts(snapshot):
    """Epoch seconds for a snapshot (ts / generated_at / now)."""
    ts = snapshot.get("ts")
    if ts is not None:
        return int(ts)
    gen = snapshot.get("generated_at")
    if gen:
        try:
            return int(datetime.datetime.fromisoformat(
                str(gen).replace("Z", "+00:00")).timestamp())
        except ValueError:
            pass
    return int(datetime.datetime.now(datetime.timezone.utc).timestamp())


def append_snapshot(path, snapshot):
    """Append one snapshot row to a JSONL history file.

    Row: ``{"ts": <epoch>, "prices": {asset: price}}``.  Creates parent
    directories.  Returns the row written.  Never overwrites history.
    """
    row = {"ts": _snapshot_ts(snapshot),
           "prices": snapshot_prices(snapshot)}
    if not row["prices"]:
        raise ValueError("snapshot contains no usable prices")
    parent = os.path.dirname(os.path.abspath(path))
    os.makedirs(parent, exist_ok=True)
    with open(path, "a") as fh:
        fh.write(json.dumps(row, sort_keys=True) + "\n")
    return row


def load_history(path):
    """Load a JSONL snapshot history.

    Returns ``{"ts": [...], "prices": {asset: [price-or-None, ...]}}``
    with rows sorted by ts and duplicate timestamps collapsed (last
    row wins).  Missing assets are ``None`` at that timestamp so every
    asset list aligns with ``ts``.  Returns empty structures when the
    file does not exist yet (no history is not an error -- it is the
    first run).
    """
    rows = []
    if os.path.exists(path):
        with open(path) as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                try:
                    row = json.loads(line)
                except ValueError:
                    continue
                prices = row.get("prices") or {}
                if isinstance(prices, dict) and row.get("ts") is not None:
                    rows.append((int(row["ts"]), prices))
    rows.sort(key=lambda r: r[0])
    deduped = {}
    for ts, prices in rows:
        deduped[ts] = prices
    ts_list = sorted(deduped)
    assets = sorted({a for p in deduped.values() for a in p})
    prices = {a: [deduped[t].get(a) for t in ts_list] for a in assets}
    return {"ts": ts_list, "prices": prices}


# ---------------------------------------------------------------------------
# loaders for history the bots already have
# ---------------------------------------------------------------------------

def load_kraken_ohlc_file(pair, interval=5,
                          data_dir="/root/cios/data/ohlc"):
    """Load one Kraken OHLC CSV into an ohlc dict (or {"error": ...})."""
    path = os.path.join(data_dir, "%s_%d.csv" % (pair, interval))
    if not os.path.exists(path):
        return {"error": "no OHLC file: %s" % path}
    rows = {"ts": [], "open": [], "high": [], "low": [],
            "close": [], "volume": []}
    with open(path, newline="") as fh:
        for row in csv.DictReader(fh):
            try:
                rows["ts"].append(int(row["ts"]))
                rows["open"].append(float(row["open"]))
                rows["high"].append(float(row["high"]))
                rows["low"].append(float(row["low"]))
                rows["close"].append(float(row["close"]))
                rows["volume"].append(float(row["volume"]))
            except (KeyError, TypeError, ValueError):
                continue
    rows["pair"] = pair
    return rows


def load_kraken_history(data_dir="/root/cios/data/ohlc", interval=5,
                        min_bars=30, pairs=None):
    """Load every Kraken OHLC CSV with >= ``min_bars`` bars.

    Returns ``{"closes": {asset: [close, ...]}, "ts": {asset: [...]},
    "ohlc": {asset: ohlc-dict}, "skipped": {asset: reason}}``.  Asset
    names are the Kraken pair with the USD quote stripped
    (``XXBTZUSD`` -> ``BTC``, ``XETHZUSD`` -> ``ETH``,
    ``PAXGUSD`` -> ``PAXG``).  Series are NOT resampled to a common
    grid here -- callers align by timestamp (see ``run_relationship_study``,
    which aligns on the shared timestamp set).
    """
    if pairs is None:
        pairs = sorted(
            f[:-len("_%d.csv" % interval)]
            for f in os.listdir(data_dir)
            if f.endswith("_%d.csv" % interval))
    closes, ts_map, ohlc_map, skipped = {}, {}, {}, {}
    for pair in pairs:
        ohlc = load_kraken_ohlc_file(pair, interval, data_dir)
        if "error" in ohlc:
            skipped[pair] = ohlc["error"]
            continue
        if len(ohlc["close"]) < min_bars:
            skipped[pair] = ("only %d bars (< %d)"
                             % (len(ohlc["close"]), min_bars))
            continue
        asset = (pair.replace("XXBT", "BTC").replace("XETH", "ETH")
                 .replace("XXRP", "XRP").replace("XXLM", "XLM")
                 .replace("XLTC", "LTC").replace("XXMR", "XMR")
                 .replace("XZEC", "ZEC").replace("XDG", "DOGE")
                 .replace("ZUSD", "").replace("USD", ""))
        closes[asset] = ohlc["close"]
        ts_map[asset] = ohlc["ts"]
        ohlc_map[asset] = ohlc
    return {"closes": closes, "ts": ts_map, "ohlc": ohlc_map,
            "skipped": skipped}


def load_kraken_closes(data_dir="/root/cios/data/ohlc", interval=5,
                       min_bars=30, pairs=None):
    """Convenience wrapper: just the {asset: closes} from
    ``load_kraken_history``."""
    return load_kraken_history(data_dir, interval, min_bars, pairs)["closes"]


def align_series(series_by_asset, ts_by_asset=None, min_grid=30):
    """Align per-asset close lists onto their shared timestamps.

    ``series_by_asset`` maps asset -> closes; ``ts_by_asset`` (same
    keys) maps asset -> timestamps.  When no timestamps are given the
    series are assumed already aligned by index.  Returns
    ``{asset: [closes on the shared grid]}``.  A single stale asset
    whose timestamps do not overlap the others is dropped rather than
    zeroing the whole study (the shared grid is grown greedily by
    dropping the asset whose removal helps most, until the grid has
    >= ``min_grid`` bars).  Assets with no overlap are dropped.
    """
    if ts_by_asset is None:
        n = min(len(v) for v in series_by_asset.values())
        return {a: list(v[:n]) for a, v in series_by_asset.items()}
    # Greedy common-grid alignment: a single stale pair (e.g. one whose
    # CSV ends days before the others) must not zero the whole study.
    # Drop, one at a time, the asset whose removal grows the shared
    # timestamp grid the most, until the grid has >= min_grid bars or
    # only two assets remain.  Dropped assets are simply absent from
    # the result (callers can diff the keys to list them).
    remaining = dict(series_by_asset)
    while len(remaining) > 2:
        grid = None
        for ts in (ts_by_asset[a] for a in remaining):
            s = set(ts)
            grid = s if grid is None else grid & s
        if grid and len(grid) >= min_grid:
            break
        best_drop, best_key = None, None
        for a in remaining:
            g = None
            for b, ts in ts_by_asset.items():
                if b == a or b not in remaining:
                    continue
                s = set(ts)
                g = s if g is None else g & s
            if g is None:
                continue
            # Prefer the drop that grows the grid most; on a tie (e.g.
            # two disjoint stale assets, where any single drop still
            # leaves an empty grid) drop the stalest asset first --
            # the one whose last bar is earliest -- never a current
            # asset merely because it sorts first alphabetically.
            key = (len(g), -max(ts_by_asset[a]))
            if best_key is None or key > best_key:
                best_drop, best_key = a, key
        if best_drop is None:
            break
        del remaining[best_drop]
    grid = None
    for ts in (ts_by_asset[a] for a in remaining):
        s = set(ts)
        grid = s if grid is None else grid & s
    if not grid:
        return {}
    grid = sorted(grid)
    out = {}
    for asset, closes in remaining.items():
        pos = {t: i for i, t in enumerate(ts_by_asset[asset])}
        if all(t in pos for t in grid):
            out[asset] = [closes[pos[t]] for t in grid]
    return out


# ---------------------------------------------------------------------------
# correlations
# ---------------------------------------------------------------------------

def rolling_correlation(a, b, window=20):
    """Rolling Pearson correlation of two series (reuses
    ``indicators.rolling_correlation``).  Pass log returns for a
    return correlation, closes for a price-level correlation.  The
    study passes log returns (see module docstring)."""
    return _rolling_corr(list(a), list(b), period=window)


def full_correlation(a, b, min_obs=MIN_OBS_CORR):
    """Full-sample Pearson correlation of two return series.

    Returns ``{"correlation": r, "n": n}`` or an insufficient-data
    record when fewer than ``min_obs`` overlapping observations exist.
    """
    x, y = _align(a, b)
    if len(x) < min_obs:
        return _insufficient(len(x), min_obs)
    r = pearson(x, y)
    if r is None:
        return _insufficient(len(x), min_obs)
    return {"correlation": r, "n": len(x)}


def classify_regimes(ohlc):
    """Per-bar regime labels for one asset, reusing the library regime
    detector (``advanced.detect_regimes``: ADX trend/range + ATR
    high-vol).  Returns a list of ``"trend"`` / ``"range"`` /
    ``"high-vol"`` (``None`` during warm-up).  A risk-on / risk-off
    split is a *market* regime, not a single-asset one: callers that
    need it pass the market (e.g. BTC) returns through
    ``correlation_by_regime`` with labels built from the market's
    rolling return sign / volatility instead.
    """
    return _detect_regimes(ohlc)


def market_regimes(market_returns, window=20):
    """Market regime labels from a market return series: ``"risk-on"``
    when the trailing ``window``-bar return is positive, ``"risk-off"``
    when negative, each split into ``"high-vol"`` / ``"low-vol"`` by
    whether trailing volatility is above its median.  Labels are
    ``None`` during warm-up.  Length matches ``market_returns``.
    """
    n = len(market_returns)
    out = [None] * n
    vols = []
    for i in range(n):
        if i + 1 < window:
            continue
        w = market_returns[i - window + 1:i + 1]
        vols.append(statistics.pstdev(w) if len(w) > 1 else 0.0)
    med_vol = statistics.median(vols) if vols else 0.0
    for i in range(window - 1, n):
        w = market_returns[i - window + 1:i + 1]
        trend = sum(w)
        vol = statistics.pstdev(w) if len(w) > 1 else 0.0
        side = "risk-on" if trend >= 0 else "risk-off"
        out[i] = side + "-" + ("high-vol" if vol >= med_vol else "low-vol")
    return out


def correlation_by_regime(a, b, regimes, min_obs=MIN_OBS_CORR):
    """Pearson correlation of ``a`` vs ``b`` within each regime label.

    ``regimes`` is a per-bar label list (same length as ``a``/``b``,
    e.g. from ``classify_regimes`` or ``market_regimes``).  Returns
    ``{"by_regime": {label: {"correlation", "n"} or insufficient},
    "regime_dependent": bool, "spread": max-min correlation across
    regimes with enough data}``.  ``regime_dependent`` is True when
    the correlation differs by >= 0.4 across regimes or flips sign
    between regimes with |r| >= 0.3 -- a correlation that holds in one
    regime and breaks in another is itself a signal.
    """
    by_regime = {}
    for label in sorted({r for r in regimes if r is not None}):
        xs = [x for x, r in zip(a, regimes) if r == label]
        ys = [y for y, r in zip(b, regimes) if r == label]
        by_regime[label] = full_correlation(xs, ys, min_obs=min_obs)
    good = {k: v["correlation"] for k, v in by_regime.items()
            if v.get("correlation") is not None}
    spread = (max(good.values()) - min(good.values())) if len(good) > 1 else 0.0
    flipped = (len(good) > 1 and min(good.values()) < -0.3
               and max(good.values()) > 0.3)
    return {"by_regime": by_regime,
            "regime_dependent": bool(spread >= 0.4 or flipped),
            "spread": spread}


# ---------------------------------------------------------------------------
# lead-lag
# ---------------------------------------------------------------------------

def lead_lag(a, b, max_lag=10, min_obs=MIN_OBS_CORR):
    """Cross-correlation of ``a`` vs ``b`` at lags ``-max_lag..max_lag``.

    Lag ``k > 0`` means ``a`` leads ``b`` by ``k`` bars
    (corr(a[t], b[t+k])); ``k < 0`` means ``b`` leads.  Returns
    ``{"best_lag", "best_corr", "leader", "lags": {k: r}, "n"}`` or an
    insufficient-data record.  ``leader`` is ``"a"``, ``"b"`` or
    ``"neither"`` (|best_corr| < 0.2 is not a lead worth naming).
    """
    if len(a) != len(b):
        raise ValueError("a and b must have equal length")
    n = len(a)
    if n - max_lag < min_obs:
        return _insufficient(n - max_lag, min_obs)
    lags = {}
    for k in range(-max_lag, max_lag + 1):
        if k >= 0:
            xs, ys = a[:n - k] if k else a, b[k:] if k else b
        else:
            xs, ys = a[-k:], b[:n + k]
        r = pearson(xs, ys)
        if r is not None:
            lags[k] = r
    if not lags:
        return _insufficient(n - max_lag, min_obs)
    best_lag = max(lags, key=lambda k: abs(lags[k]))
    best_corr = lags[best_lag]
    leader = ("a" if best_lag > 0 else
              "b" if best_lag < 0 else "neither")
    if abs(best_corr) < 0.2:
        leader = "neither"
    return {"best_lag": best_lag, "best_corr": best_corr,
            "leader": leader, "lags": lags, "n": n - abs(best_lag)}


# ---------------------------------------------------------------------------
# cointegration / beta / contagion
# ---------------------------------------------------------------------------

def cointegrated_pairs(series_by_asset, min_obs=MIN_OBS_COINTEGRATION):
    """Engle-Granger test for every pair (reuses
    ``indicators.cointegration``).

    Returns ``{"pairs": [...], "insufficient": [...]}``; each pair
    entry has ``a``, ``b``, ``cointegrated`` (5% level),
    ``hedge_ratio``, ``alpha``, ``adf_statistic``, ``half_life_bars``
    and ``n``.  Sorted most-stationary (lowest ADF) first.  Only
    pairs with >= ``min_obs`` overlapping closes are tested.
    """
    assets = sorted(series_by_asset)
    pairs, insufficient = [], []
    for i, a in enumerate(assets):
        for b in assets[i + 1:]:
            x, y = _align(series_by_asset[a], series_by_asset[b])
            if len(x) < min_obs:
                insufficient.append({"a": a, "b": b,
                                     "status": "insufficient data",
                                     "n": len(x), "min_obs": min_obs})
                continue
            try:
                res = _eg_cointegration(x, y)
            except ValueError as exc:
                insufficient.append({"a": a, "b": b,
                                     "status": "insufficient data",
                                     "n": len(x), "min_obs": min_obs,
                                     "error": str(exc)})
                continue
            pairs.append({"a": a, "b": b,
                          "cointegrated": res["cointegrated_5pct"],
                          "hedge_ratio": res["hedge_ratio"],
                          "alpha": res["alpha"],
                          "adf_statistic": res["adf_statistic"],
                          "half_life_bars": res["half_life"],
                          "n": len(x)})
    pairs.sort(key=lambda p: p["adf_statistic"])
    return {"pairs": pairs, "insufficient": insufficient}


def beta(asset_returns, market_returns, min_obs=MIN_OBS_CORR):
    """OLS beta of an asset on a market: slope of asset returns on
    market returns.  Returns ``{"beta", "alpha", "r_squared",
    "correlation", "n"}`` or an insufficient-data record."""
    x, y = _align(market_returns, asset_returns)
    if len(x) < min_obs:
        return _insufficient(len(x), min_obs)
    slope, intercept, r2 = _ols(x, y)
    return {"beta": slope, "alpha": intercept, "r_squared": r2,
            "correlation": pearson(x, y), "n": len(x)}


def betas_vs_market(returns_by_asset, market, min_obs=MIN_OBS_CORR):
    """``beta`` of every asset against ``market`` (an asset name in
    ``returns_by_asset``).  Returns ``{asset: beta-record}``."""
    if market not in returns_by_asset:
        raise ValueError("market %r not in returns_by_asset" % market)
    out = {}
    for asset, rets in returns_by_asset.items():
        if asset == market:
            continue
        out[asset] = beta(rets, returns_by_asset[market],
                          min_obs=min_obs)
    return out


def shock_propagation(returns_by_asset, shock_asset, shock_threshold=0.03,
                      horizon=12, min_events=MIN_SHOCK_EVENTS):
    """What happens in every other market after a sharp move in
    ``shock_asset`` (|return| > ``shock_threshold`` in one bar).

    For each other asset: the mean cumulative return over the next
    ``horizon`` bars after each shock, and ``speed_bars`` -- the first
    bar at which the mean cumulative move exceeds half its eventual
    (``horizon``-bar) size (None when it never reaches half, i.e. the
    move is back-loaded or absent).  ``insulated`` is True when
    |mean move| < 0.25 * the shock size.  Returns
    ``{"shock_asset", "n_events", "threshold", "horizon", "assets":
    {...}}`` or an insufficient-data record when too few shock bars
    exist.
    """
    if shock_asset not in returns_by_asset:
        raise ValueError("shock_asset %r not in returns_by_asset"
                         % shock_asset)
    shock_rets = returns_by_asset[shock_asset]
    events = [i for i, r in enumerate(shock_rets)
              if r is not None and abs(r) > shock_threshold]
    events = [i for i in events if i + horizon < len(shock_rets)]
    if len(events) < min_events:
        return {"status": "insufficient data", "n_events": len(events),
                "min_events": min_events, "shock_asset": shock_asset}
    mean_shock = statistics.mean([abs(shock_rets[i]) for i in events])
    out = {"shock_asset": shock_asset, "n_events": len(events),
           "threshold": shock_threshold, "horizon": horizon,
           "mean_abs_shock": mean_shock, "assets": {}}
    for asset, rets in returns_by_asset.items():
        if asset == shock_asset:
            continue
        # mean cumulative path over the horizon, averaged over events
        path = []
        for h in range(1, horizon + 1):
            moves = []
            for i in events:
                seg = rets[i + 1:i + 1 + h]
                if len(seg) == h and all(v is not None for v in seg):
                    moves.append(sum(seg))
            path.append(statistics.mean(moves) if moves else None)
        eventual = path[-1]
        speed = None
        if eventual is not None and eventual != 0:
            half = abs(eventual) / 2.0
            for h, v in enumerate(path, start=1):
                if v is not None and abs(v) >= half:
                    speed = h
                    break
        out["assets"][asset] = {
            "mean_move_horizon": eventual,
            "mean_move_per_bar": (eventual / horizon
                                  if eventual is not None else None),
            "path": path,
            "speed_bars": speed,
            "insulated": (eventual is None
                          or abs(eventual) < 0.25 * mean_shock),
        }
    return out


# ---------------------------------------------------------------------------
# relationship signals (standard generate_signals interface)
# ---------------------------------------------------------------------------

def lead_lag_signal(leader_returns, follower_closes, lag, threshold):
    """A move in the leading asset predicts the follower.

    Per-bar list (same length as ``follower_closes``): at bar ``i``,
    +1 when the leader's return ``lag`` bars ago exceeded
    ``+threshold``, -1 when it was below ``-threshold``, else 0.
    No look-ahead: only leader returns up to bar ``i - lag`` are used.
    ``leader_returns`` is indexed like a return series (bar ``i`` is
    the return ending at bar ``i``); pass a list the same length as
    ``follower_closes`` with ``None``/0.0 at index 0.
    """
    n = len(follower_closes)
    out = [0] * n
    for i in range(n):
        j = i - lag
        if j < 0 or j >= len(leader_returns):
            continue
        r = leader_returns[j]
        if r is None:
            continue
        if r > threshold:
            out[i] = 1
        elif r < -threshold:
            out[i] = -1
    return out


def spread_signal(series_a, series_b, hedge_ratio, z_threshold,
                  lookback=20, exit_z=0.5):
    """Cointegration spread stretched too far -> mean-reversion signal.

    Spread = ``a - hedge_ratio * b``; per-bar +1 when its rolling
    z-score < ``-z_threshold`` (spread cheap: long the spread), -1
    when z > ``+z_threshold`` (spread rich: short the spread), holding
    the position until |z| < ``exit_z``.  0 during warm-up.
    """
    if len(series_a) != len(series_b):
        raise ValueError("series_a and series_b must have equal length")
    spread = [x - hedge_ratio * y for x, y in zip(series_a, series_b)]
    z = _zscore(spread, lookback)
    out = [0] * len(spread)
    pos = 0
    for i, zi in enumerate(z):
        if zi is None:
            out[i] = pos
            continue
        if zi < -z_threshold:
            pos = 1
        elif zi > z_threshold:
            pos = -1
        elif abs(zi) < exit_z:
            pos = 0
        out[i] = pos
    return out


def correlation_breakdown_signal(a, b, window=20, threshold=0.5,
                                 baseline_window=100):
    """A normally-tight relationship has broken -> signal.

    Rolling correlation (on the series as passed -- callers pass log
    returns) is compared with the longer-baseline correlation.  The
    signal is 1 on bars where the relationship is broken
    (|rolling corr| < ``threshold`` while |baseline corr| >=
    ``threshold``), else 0.  A breakdown is an exit / stand-aside
    trigger for strategies that assume the relationship, and a
    regime-change flag for the study -- it is not itself a directional
    position, which is why it returns 1/0 rather than +1/-1.
    """
    n = len(a)
    roll = _rolling_corr(list(a), list(b), period=window)
    base = _rolling_corr(list(a), list(b), period=baseline_window)
    out = [0] * n
    for i in range(n):
        if roll[i] is None or base[i] is None:
            continue
        if abs(base[i]) >= threshold and abs(roll[i]) < threshold:
            out[i] = 1
    return out


def _tag(fn, factory_name, params):
    fn.factory = factory_name
    fn.params = dict(params)
    return fn


def lead_lag_strategy(leader_key="close_leader", lag=2, threshold=0.005):
    """Strategy factory: trade the follower on the leader's lagged move.

    The ``ohlc`` dict carries the follower as ``close`` and the
    leader's closes under ``leader_key`` (default ``"close_leader"``).
    Built by ``register_relationship_strategies`` as ``"rel_lead_lag"``.
    """
    def generate_signals(ohlc):
        follower = [float(c) for c in ohlc["close"]]
        if leader_key not in ohlc:
            raise ValueError("lead_lag_strategy needs ohlc[%r] (leader "
                             "closes)" % leader_key)
        leader = [float(c) for c in ohlc[leader_key]]
        if len(leader) != len(follower):
            raise ValueError("leader and follower closes must align")
        leader_rets = [0.0] + [math.log(leader[i] / leader[i - 1])
                               for i in range(1, len(leader))]
        return lead_lag_signal(leader_rets, follower, lag, threshold)
    return _tag(generate_signals, "rel_lead_lag",
                {"leader_key": leader_key, "lag": lag,
                 "threshold": threshold})


def spread_strategy(lookback=20, entry_z=2.0, exit_z=0.5,
                    hedge_ratio=None):
    """Strategy factory: mean-revert the cointegration spread.

    Same interface as ``strategies.pairs_zscore`` (second leg as
    ``close2``); the hedge ratio is estimated by OLS when not given.
    Registered as ``"rel_spread"``.
    """
    def generate_signals(ohlc):
        a = [float(c) for c in ohlc["close"]]
        if "close2" not in ohlc:
            raise ValueError("spread_strategy needs ohlc['close2']")
        b = [float(c) for c in ohlc["close2"]]
        if len(a) != len(b):
            raise ValueError("close and close2 must have equal length")
        hr = hedge_ratio
        if hr is None:
            ma = sum(a) / len(a)
            mb = sum(b) / len(b)
            var_b = sum((v - mb) ** 2 for v in b)
            hr = (sum((x - mb) * (y - ma) for x, y in zip(b, a)) / var_b
                  if var_b != 0 else 1.0)
        return spread_signal(a, b, hr, entry_z, lookback=lookback,
                             exit_z=exit_z)
    return _tag(generate_signals, "rel_spread",
                {"lookback": lookback, "entry_z": entry_z,
                 "exit_z": exit_z, "hedge_ratio": hedge_ratio})


def correlation_breakdown_strategy(window=20, threshold=0.5,
                                   baseline_window=100):
    """Strategy factory: flag bars where the follower/leader
    relationship has broken down.  ``ohlc`` carries the second series
    as ``close2``.  Registered as ``"rel_corr_breakdown"``; returns
    1 on breakdown bars, 0 otherwise (a stand-aside flag, not a
    directional position -- see ``correlation_breakdown_signal``).
    """
    def generate_signals(ohlc):
        a = log_returns([float(c) for c in ohlc["close"]])
        if "close2" not in ohlc:
            raise ValueError("correlation_breakdown_strategy needs "
                             "ohlc['close2']")
        b = log_returns([float(c) for c in ohlc["close2"]])
        sig = correlation_breakdown_signal(
            a, b, window=window, threshold=threshold,
            baseline_window=baseline_window)
        return [0] + sig  # returns are one bar shorter than closes
    return _tag(generate_signals, "rel_corr_breakdown",
                {"window": window, "threshold": threshold,
                 "baseline_window": baseline_window})


RELATIONSHIP_STRATEGIES = {
    "rel_lead_lag": lead_lag_strategy,
    "rel_spread": spread_strategy,
    "rel_corr_breakdown": correlation_breakdown_strategy,
}


def register_relationship_strategies(registry):
    """Add the three relationship strategies to a strategy registry
    (e.g. ``strategies.REGISTRY``).  Returns the registry.  The evolve
    loops can then propose them by name and the false-positive gate
    (``validate.validate_strategy``) tests them like any other
    strategy -- with the usual ``ohlc`` additions (``close_leader``
    for ``rel_lead_lag``, ``close2`` for the other two).  Nothing here
    wires them into any loop; that is the wiring agent's job.
    """
    registry.update(RELATIONSHIP_STRATEGIES)
    return registry


# ---------------------------------------------------------------------------
# the re-runnable study
# ---------------------------------------------------------------------------

def _pairwise_correlations(returns_by_asset, min_obs=MIN_OBS_CORR,
                           top_n=15):
    """Full-sample return correlations for every pair, strongest first."""
    assets = sorted(returns_by_asset)
    rows, insufficient = [], []
    for i, a in enumerate(assets):
        for b in assets[i + 1:]:
            rec = full_correlation(returns_by_asset[a],
                                   returns_by_asset[b], min_obs=min_obs)
            if rec.get("correlation") is None:
                insufficient.append({"a": a, "b": b, **rec})
            else:
                rows.append({"a": a, "b": b,
                             "correlation": rec["correlation"],
                             "n": rec["n"]})
    rows.sort(key=lambda r: abs(r["correlation"]), reverse=True)
    return {"strongest": rows[:top_n], "all": rows,
            "insufficient": insufficient}


def _all_lead_lag(returns_by_asset, max_lag=10, min_obs=MIN_OBS_CORR,
                  top_n=15):
    """Lead-lag for every ordered pair (a leads b and b leads a are
    both covered by the signed lag).  Strongest |best_corr| first,
    keeping only pairs where a leader is actually named."""
    assets = sorted(returns_by_asset)
    rows, insufficient = [], []
    for i, a in enumerate(assets):
        for b in assets[i + 1:]:
            rec = lead_lag(returns_by_asset[a], returns_by_asset[b],
                           max_lag=max_lag, min_obs=min_obs)
            if rec.get("best_corr") is None:
                insufficient.append({"a": a, "b": b, **rec})
                continue
            leader = a if rec["leader"] == "a" else (
                b if rec["leader"] == "b" else None)
            rows.append({"a": a, "b": b, "leader": leader,
                         "best_lag": rec["best_lag"],
                         "best_corr": rec["best_corr"], "n": rec["n"]})
    rows.sort(key=lambda r: abs(r["best_corr"]), reverse=True)
    return {"strongest": rows[:top_n], "all": rows,
            "insufficient": insufficient}


def _all_breakdowns(returns_by_asset, window=20, threshold=0.5,
                    baseline_window=100, min_obs=MIN_OBS_CORR):
    """Pairs whose rolling correlation has broken down from a tight
    baseline recently (last 20% of bars).  Returns the pairs with a
    breakdown active in the recent window, with the baseline and
    current rolling correlation.
    """
    assets = sorted(returns_by_asset)
    out = []
    for i, a in enumerate(assets):
        for b in assets[i + 1:]:
            x, y = _align(returns_by_asset[a], returns_by_asset[b])
            if len(x) < max(min_obs, baseline_window):
                continue
            base = full_correlation(x, y, min_obs=min_obs)
            if base.get("correlation") is None:
                continue
            roll = _rolling_corr(x, y, period=window)
            recent = [r for r in roll[-len(roll) // 5:] if r is not None]
            if not recent:
                continue
            current = statistics.mean(recent)
            if (abs(base["correlation"]) >= threshold
                    and abs(current) < threshold):
                out.append({"a": a, "b": b,
                            "baseline_correlation": base["correlation"],
                            "recent_rolling_correlation": current,
                            "n": len(x)})
    out.sort(key=lambda r: abs(r["baseline_correlation"]
                               - r["recent_rolling_correlation"]),
             reverse=True)
    return out


def run_relationship_study(series_by_asset, market="BTC", max_lag=10,
                           window=20, shock_threshold=0.03,
                           shock_horizon=12, bar_minutes=None,
                           min_obs=MIN_OBS_CORR,
                           regimes_ohlc=None, top_n=15):
    """Run the full study on {asset: closes} (aligned by index).

    Returns a report ``{"at", "bar_minutes", "n_bars", "assets",
    "correlations", "lead_lag", "cointegrated", "betas", "contagion",
    "breakdowns", "regime_correlations"}``.  Every section carries
    its own ``insufficient`` list -- a short series never produces a
    fake finding.  Correlations / lead-lag / betas / contagion are
    computed on log returns; cointegration on closes.  When
    ``regimes_ohlc`` (an ohlc dict for the market asset) is given,
    per-regime correlations are computed for the strongest pairs.
    """
    assets = sorted(series_by_asset)
    returns = {}
    for a in assets:
        try:
            returns[a] = log_returns(series_by_asset[a])
        except ValueError:
            continue
    n_bars = min((len(v) for v in series_by_asset.values()),
                 default=0)
    report = {
        "at": datetime.datetime.now(
            datetime.timezone.utc).isoformat(),
        "bar_minutes": bar_minutes,
        "n_bars": n_bars,
        "assets": assets,
        "correlations": _pairwise_correlations(
            returns, min_obs=min_obs, top_n=top_n),
        "lead_lag": _all_lead_lag(returns, max_lag=max_lag,
                                  min_obs=min_obs, top_n=top_n),
        "cointegrated": cointegrated_pairs(series_by_asset),
        "betas": (betas_vs_market(returns, market, min_obs=min_obs)
                  if market in returns else
                  {"status": "insufficient data",
                   "detail": "market %r not in series" % market}),
        "contagion": (shock_propagation(
            returns, market, shock_threshold=shock_threshold,
            horizon=shock_horizon)
            if market in returns else
            {"status": "insufficient data",
             "detail": "market %r not in series" % market}),
        "breakdowns": _all_breakdowns(
            returns, window=window, baseline_window=100),
        "regime_correlations": {},
    }
    if regimes_ohlc is not None:
        try:
            regimes = _detect_regimes(regimes_ohlc)
            # regime labels align with closes; returns are one shorter,
            # so drop the first label.
            reg_rets = regimes[1:]
            for row in report["correlations"]["strongest"][:5]:
                a, b = row["a"], row["b"]
                x, y = _align(returns[a], returns[b])
                rr = reg_rets[:len(x)] if len(reg_rets) >= len(x) else reg_rets
                if len(rr) == len(x):
                    report["regime_correlations"]["%s/%s" % (a, b)] = (
                        correlation_by_regime(x, y, rr, min_obs=min_obs))
        except Exception as exc:  # regime split is advisory, never fatal
            report["regime_correlations"] = {"error": str(exc)}
    return report


def compare_studies(prev_report, new_report, delta=0.15):
    """Diff two study reports.

    Returns ``{"strengthened", "weakened", "broken", "flipped",
    "new_cointegrated", "lost_cointegrated"}`` where each correlation
    entry is ``{"a", "b", "prev", "new", "delta"}``.  A pair is
    *strengthened* when |r| rose by >= ``delta``, *weakened* when it
    fell by >= ``delta``, *broken* when it was tight (|r| >= 0.5) and
    is now loose (|r| < 0.3), *flipped* when the sign changed with
    |r| >= 0.3 on both sides.
    """
    def corr_map(report):
        out = {}
        for row in (report.get("correlations") or {}).get("all", []):
            out[(row["a"], row["b"])] = row["correlation"]
        return out
    prev = corr_map(prev_report or {})
    new = corr_map(new_report or {})
    strengthened, weakened, broken, flipped = [], [], [], []
    for key in sorted(set(prev) & set(new)):
        p, n = prev[key], new[key]
        entry = {"a": key[0], "b": key[1], "prev": p, "new": n,
                 "delta": n - p}
        if abs(n) - abs(p) >= delta:
            strengthened.append(entry)
        elif abs(p) - abs(n) >= delta:
            weakened.append(entry)
        if abs(p) >= 0.5 and abs(n) < 0.3:
            broken.append(entry)
        if p * n < 0 and abs(p) >= 0.3 and abs(n) >= 0.3:
            flipped.append(entry)
    def coint_set(report):
        return {(r["a"], r["b"]) for r in
                (report.get("cointegrated") or {}).get("pairs", [])
                if r.get("cointegrated")}
    prev_c, new_c = coint_set(prev_report or {}), coint_set(new_report or {})
    return {
        "strengthened": strengthened,
        "weakened": weakened,
        "broken": broken,
        "flipped": flipped,
        "new_cointegrated": sorted(new_c - prev_c),
        "lost_cointegrated": sorted(prev_c - new_c),
    }
