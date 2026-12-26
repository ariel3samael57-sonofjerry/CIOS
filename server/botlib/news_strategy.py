"""News-sentiment signals for the strategy framework (paper only).

Turns an aggregated sentiment series plus event-study results into a
per-bar desired position (+1 long / -1 short / 0 flat) that the evolve
loops can backtest and promote exactly like any other strategy.

Validation discipline (matches the intel pipeline's own rule: intel
features carry zero weight until replay/shadow validation says otherwise)
------------------------------------------------------------------------
* When ``event_study_results`` are supplied, a kind of news only produces a
  position when the event study has *enough* observations of that kind
  (``min_n``) AND the historical mean move points the same way as the
  sentiment AND the hit rate clears ``min_hit_rate``. Unknown kinds and
  thin kinds produce flat — no signal, not a guess.
* When no event-study results are supplied, sentiment alone drives the
  signal (``require_validation=False`` path). That mode is for shadow /
  backtest exploration only: it is explicitly unvalidated and must not be
  promoted to a live weight on its own.

Interface (shared botlib strategy framework)
---------------------------------------------
``generate_signals(ohlc, sentiment_series=None, ...) -> list[int]`` matches
the framework's ``generate_signals(ohlc)`` contract: ``ohlc`` is a dict
with ``ts`` (epoch seconds) and ``close`` lists (a list of ``(ts, o, h, l,
c)`` rows or a list of ``{'ts':..., 'close':...}`` dicts is also accepted),
``sentiment_series`` is ``{bar_ts: score}`` or ``{bar_ts: (score, kind)}``
or a list of ``(ts, score[, kind])``. The returned list is aligned to the
ohlc bars; a bar with no news at or before it is flat (0). No look-ahead:
each bar uses only sentiment from bars at or before its own close.

Registration: call :func:`register_news_strategies` with the framework's
REGISTRY (a dict, or any object with a ``register(name, fn)`` method) to
add ``news_sentiment``. If the framework's ``strategies.py`` does not exist
yet, this module still imports and works standalone — registration is a
separate explicit step.
"""

from __future__ import annotations

import bisect

try:  # package import (botlib.news_strategy)
    from .event_study import DEFAULT_WINDOWS, NEUTRAL_EPS
except ImportError:  # standalone import (tests / scripts on sys.path)
    from event_study import DEFAULT_WINDOWS, NEUTRAL_EPS


def _as_series(sentiment_series):
    """Normalise a sentiment series to a sorted [(ts, score, kind)] list."""
    if not sentiment_series:
        return []
    items = []
    if isinstance(sentiment_series, dict):
        raw = sorted(sentiment_series.items())
        for ts, v in raw:
            if isinstance(v, (tuple, list)):
                score = v[0]
                kind = v[1] if len(v) > 1 else None
            else:
                score, kind = v, None
            items.append((float(ts), float(score), kind))
    else:
        for row in sentiment_series:
            row = tuple(row)
            ts, score = float(row[0]), float(row[1])
            kind = row[2] if len(row) > 2 else None
            items.append((ts, score, kind))
    items.sort(key=lambda r: r[0])
    return items


def expected_move(sentiment, kind, results=None, window=86400):
    """Expected fractional price move for a sentiment reading.

    From the event study: the historical mean move for ``kind`` at ``window``
    (falling back to the overall mean when the kind is unknown), scaled by
    ``|sentiment|`` and signed by the sentiment. Returns 0.0 when there is
    no event-study data, or when the kind has fewer than 3 observations
    (too thin to quote an expectation).
    """
    if results is None:
        return 0.0
    by_kind = results.get("by_kind") or {}
    stats = (by_kind.get(kind) or {}).get(window) if kind else None
    if stats is None or (stats.get("n") or 0) < 3 or stats.get("mean") is None:
        stats = (results.get("overall") or {}).get(window)
    if stats is None or (stats.get("n") or 0) < 3 or stats.get("mean") is None:
        return 0.0
    return round(float(stats["mean"]) * abs(float(sentiment))
                 * (1 if float(sentiment) >= 0 else -1), 6)


def _kind_validated(kind, score, results, window, min_n, min_hit_rate):
    """True if the event study endorses trading this kind this way."""
    if results is None:
        return True  # unvalidated mode: sentiment alone (shadow only)
    by_kind = results.get("by_kind") or {}
    stats = (by_kind.get(kind) or {}).get(window) if kind else None
    if stats is None:
        return False  # unknown kind: no evidence, no position
    if (stats.get("n") or 0) < min_n:
        return False  # too thin to trust
    mean = stats.get("mean")
    hit = stats.get("hit_rate")
    if mean is None or mean == 0:
        return False
    if (mean > 0) != (score > 0):
        return False  # history says this news moves the *other* way
    if hit is not None and hit < min_hit_rate:
        return False
    return True


def news_signals(sentiment_series, event_study_results=None, threshold=0.2,
                 window=86400, min_n=3, min_hit_rate=0.5):
    """Per-bar desired positions from a sentiment series.

    ``sentiment_series`` is ``{bar_ts: score}`` or ``{bar_ts: (score,
    kind)}`` (or the equivalent list form). Returns ``(bars, positions)``
    where ``bars`` is the sorted bar timestamps and ``positions`` the
    aligned ``list[int]`` of +1/-1/0. Long when sentiment exceeds
    ``+threshold`` and the event study (if given) endorses the kind;
    short when below ``-threshold`` and endorsed; flat otherwise.
    """
    series = _as_series(sentiment_series)
    bars = [ts for ts, _, _ in series]
    positions = []
    for _, score, kind in series:
        if abs(score) < threshold:
            positions.append(0)
            continue
        if not _kind_validated(kind, score, event_study_results, window,
                               min_n, min_hit_rate):
            positions.append(0)
            continue
        positions.append(1 if score > 0 else -1)
    return bars, positions


def _ohlc_lists(ohlc):
    """Extract (ts_list, close_list) from the framework's ohlc shapes."""
    if isinstance(ohlc, dict):
        ts = ohlc.get("ts") or ohlc.get("timestamps") or ohlc.get("time")
        cl = ohlc.get("close") or ohlc.get("closes")
        if ts is None or cl is None:
            raise ValueError("ohlc dict needs 'ts' and 'close' lists")
        return [float(t) for t in ts], [float(c) for c in cl]
    rows = list(ohlc)
    if not rows:
        return [], []
    if isinstance(rows[0], dict):
        return ([float(r["ts"]) for r in rows],
                [float(r["close"]) for r in rows])
    # (ts, open, high, low, close[, ...]) rows
    return [float(r[0]) for r in rows], [float(r[4]) for r in rows]


def generate_signals(ohlc, sentiment_series=None, threshold=0.2,
                     event_study_results=None, window=86400, min_n=3,
                     min_hit_rate=0.5, **kwargs):
    """Framework-compatible signal generator: ``generate_signals(ohlc)``.

    Returns ``list[int]`` (+1/-1/0) aligned to the ohlc bars. Each bar uses
    the latest sentiment at or before its close (no look-ahead); bars with
    no news yet are flat. With no ``sentiment_series`` the strategy is
    flat everywhere (no news, no position).
    """
    ts_list, _closes = _ohlc_lists(ohlc)
    n = len(ts_list)
    if n == 0:
        return []
    series = _as_series(sentiment_series)
    if not series:
        return [0] * n
    s_ts = [s[0] for s in series]
    out = []
    for t in ts_list:
        i = bisect.bisect_right(s_ts, t) - 1
        if i < 0:
            out.append(0)
            continue
        _, score, kind = series[i]
        if abs(score) < threshold:
            out.append(0)
            continue
        if not _kind_validated(kind, score, event_study_results, window,
                               min_n, min_hit_rate):
            out.append(0)
            continue
        out.append(1 if score > 0 else -1)
    return out


def register_news_strategies(registry):
    """Register the news strategies in the framework REGISTRY.

    ``registry`` may be a plain dict (``registry[name] = fn``) or an object
    with a ``register(name, fn)`` method. Registers:

    * ``news_sentiment`` — ``generate_signals`` with default thresholds.
    * ``news_sentiment_strict`` — same, but ``threshold=0.3``.

    Returns the list of registered names. The registered callables accept
    the framework's ``generate_signals(ohlc)`` signature; sentiment and
    event-study data are attached by the caller via ``functools.partial``
    or by passing them as keyword arguments.
    """
    def _make(**defaults):
        def fn(ohlc, **kw):
            merged = dict(defaults)
            merged.update(kw)
            return generate_signals(ohlc, **merged)
        fn.__name__ = "news_sentiment"
        return fn

    names = []
    for name, fn in (("news_sentiment", _make()),
                     ("news_sentiment_strict", _make(threshold=0.3))):
        if hasattr(registry, "register"):
            registry.register(name, fn)
        else:
            registry[name] = fn
        names.append(name)
    return names
