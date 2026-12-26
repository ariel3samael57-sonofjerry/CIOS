"""Event studies: which news actually moves which market, by how much.

Pure stdlib. Given timestamped prices and timestamped news events (each with
a sentiment score and a kind), measure the price move after each event over
several windows, with the equal-length move *before* the event as a
pre-trend control, and aggregate by news kind and by sentiment-strength
bucket. This is how the bots learn which news is worth trading on — and
which is noise — instead of assuming every headline matters.

Conventions
-----------
* ``prices``: list of ``(ts, close)`` sorted by ts (epoch seconds).
* ``events``: list of ``(ts, sentiment_score, kind)``.
* A move over window ``w`` is ``close(at-or-after ts+w) / close(at-or-before
  ts) - 1``. If the window runs past the end of the price series, that
  window is skipped for that event (counted in ``skipped``) rather than
  measured on a truncated window.
* Hit rate = fraction of events whose post-event move went in the sentiment
  direction (sign of move == sign of score). Neutral-score events (score
  within +/-0.05) are excluded from hit rate.
* The t-stat is the mean move divided by its standard error (vs a null of
  zero move). With the small samples the bots usually have, |t| > 2 is
  "worth a second look", not proof — the module says so in its output.
"""

from __future__ import annotations

import bisect
import math
import statistics

DEFAULT_WINDOWS = (3600, 14400, 86400, 259200)  # +1h, +4h, +24h, +3d
NEUTRAL_EPS = 0.05


def sentiment_bucket(score):
    """Strength bucket for a sentiment score."""
    if score >= 0.5:
        return "strong_pos"
    if score > NEUTRAL_EPS:
        return "weak_pos"
    if score <= -0.5:
        return "strong_neg"
    if score < -NEUTRAL_EPS:
        return "weak_neg"
    return "neutral"


def _price_at_or_before(ts_list, closes, ts):
    """Close of the last bar at or before ``ts`` (None if none exists)."""
    i = bisect.bisect_right(ts_list, ts) - 1
    return closes[i] if i >= 0 else None


def _price_at_or_after(ts_list, closes, ts):
    """Close of the first bar at or after ``ts`` (None if beyond the end)."""
    i = bisect.bisect_left(ts_list, ts)
    return closes[i] if i < len(closes) else None


def _stats(moves, hits):
    """Aggregate stats for one group/window. ``moves``: list of returns;
    ``hits``: list of bool/None (None = neutral event, excluded)."""
    n = len(moves)
    if n == 0:
        return {"n": 0, "mean": None, "median": None, "hit_rate": None,
                "t_stat": None, "significant": False}
    mean = sum(moves) / n
    median = statistics.median(moves)
    scored_hits = [h for h in hits if h is not None]
    hit_rate = (sum(scored_hits) / len(scored_hits)) if scored_hits else None
    t_stat = None
    if n >= 3:  # t-stats on n<3 are meaningless (sd~0 can fake |t| in the 1000s)
        sd = statistics.stdev(moves)
        if sd > 0:
            t_stat = mean / (sd / math.sqrt(n))
    return {"n": n, "mean": round(mean, 6), "median": round(median, 6),
            "hit_rate": round(hit_rate, 4) if hit_rate is not None else None,
            "t_stat": round(t_stat, 3) if t_stat is not None else None,
            "significant": bool(t_stat is not None and abs(t_stat) > 2.0)}


def event_study(prices, events, windows=DEFAULT_WINDOWS):
    """Run an event study.

    Returns ``{'windows': [...], 'by_kind': {kind: {window: stats}},
    'by_bucket': {bucket: {window: stats}}, 'overall': {window: stats},
    'n_events': int, 'n_usable': int, 'n_skipped': int}`` where each stats
    dict also carries ``pre_mean`` (mean pre-trend move over the same
    window, the control) and ``skipped`` (events whose window ran past the
    end of the price series).
    """
    prices = sorted(prices)
    ts_list = [p[0] for p in prices]
    closes = [float(p[1]) for p in prices]
    windows = tuple(int(w) for w in windows)

    # group -> window -> {"moves": [], "hits": [], "pre": [], "skipped": n}
    groups = {}

    def _group(key):
        return groups.setdefault(key, {w: {"moves": [], "hits": [], "pre": [], "skipped": 0}
                                       for w in windows})

    n_usable = 0
    n_skipped = 0
    for ev_ts, score, kind in events:
        try:
            ev_ts = float(ev_ts)
            score = float(score)
        except (TypeError, ValueError):
            continue
        base = _price_at_or_before(ts_list, closes, ev_ts)
        if base is None or base <= 0:
            n_skipped += 1
            continue
        n_usable += 1
        bucket = sentiment_bucket(score)
        keys = [("kind", str(kind or "general")), ("bucket", bucket), ("overall", "all")]
        for w in windows:
            after = _price_at_or_after(ts_list, closes, ev_ts + w)
            before = _price_at_or_before(ts_list, closes, ev_ts - w)
            for gk, gv in keys:
                g = _group((gk, gv))[w]
                if after is None:
                    g["skipped"] += 1
                    continue
                g["moves"].append(after / base - 1.0)
                if abs(score) <= NEUTRAL_EPS:
                    g["hits"].append(None)
                else:
                    g["hits"].append((after > base) == (score > 0))
                if before is not None and before > 0:
                    g["pre"].append(base / before - 1.0)

    def _finish(gdict):
        out = {}
        for w in windows:
            g = gdict[w]
            st = _stats(g["moves"], g["hits"])
            st["pre_mean"] = (round(sum(g["pre"]) / len(g["pre"]), 6)
                              if g["pre"] else None)
            st["skipped"] = g["skipped"]
            out[w] = st
        return out

    by_kind, by_bucket = {}, {}
    for (gk, gv), gdict in groups.items():
        if gk == "kind":
            by_kind[gv] = _finish(gdict)
        elif gk == "bucket":
            by_bucket[gv] = _finish(gdict)
    overall = _finish(groups[("overall", "all")]) if ("overall", "all") in groups else {
        w: _stats([], []) for w in windows}

    return {"windows": list(windows), "by_kind": by_kind,
            "by_bucket": by_bucket, "overall": overall,
            "n_events": len(events), "n_usable": n_usable,
            "n_skipped": n_skipped}


def _fmt_pct(x):
    return "n/a" if x is None else "%+.2f%%" % (x * 100.0)


def summarize(results):
    """Human-readable summary lines for an event-study result dict."""
    lines = ["Event study: %d events (%d usable, %d skipped: no price at event)"
             % (results["n_events"], results["n_usable"], results["n_skipped"])]
    for w in results["windows"]:
        o = results["overall"][w]
        hours = w / 3600.0
        wlabel = ("+%gh" % hours) if hours < 24 else ("+%gd" % (hours / 24.0))
        lines.append("  overall %s: n=%d mean=%s median=%s hit=%s t=%s%s pre-trend mean=%s"
                     % (wlabel, o["n"], _fmt_pct(o["mean"]), _fmt_pct(o["median"]),
                        ("%.0f%%" % (o["hit_rate"] * 100)) if o["hit_rate"] is not None else "n/a",
                        o["t_stat"] if o["t_stat"] is not None else "n/a",
                        " SIGNIFICANT" if o["significant"] else "",
                        _fmt_pct(o["pre_mean"])))
    for kind in sorted(results["by_kind"]):
        for w in results["windows"]:
            s = results["by_kind"][kind][w]
            if s["n"] == 0:
                continue
            hours = w / 3600.0
            wlabel = ("+%gh" % hours) if hours < 24 else ("+%gd" % (hours / 24.0))
            lines.append("  kind %-16s %s: n=%d mean=%s hit=%s t=%s%s"
                         % (kind, wlabel, s["n"], _fmt_pct(s["mean"]),
                            ("%.0f%%" % (s["hit_rate"] * 100)) if s["hit_rate"] is not None else "n/a",
                            s["t_stat"] if s["t_stat"] is not None else "n/a",
                            " SIGNIFICANT" if s["significant"] else ""))
    for bucket in sorted(results["by_bucket"]):
        for w in results["windows"]:
            s = results["by_bucket"][bucket][w]
            if s["n"] == 0:
                continue
            hours = w / 3600.0
            wlabel = ("+%gh" % hours) if hours < 24 else ("+%gd" % (hours / 24.0))
            lines.append("  bucket %-11s %s: n=%d mean=%s hit=%s t=%s"
                         % (bucket, wlabel, s["n"], _fmt_pct(s["mean"]),
                            ("%.0f%%" % (s["hit_rate"] * 100)) if s["hit_rate"] is not None else "n/a",
                            s["t_stat"] if s["t_stat"] is not None else "n/a"))
    if results["n_usable"] < 30:
        lines.append("  NOTE: n=%d is small; treat every number above as "
                     "exploratory, not evidence. Re-run once the intel "
                     "pipeline has produced 30+ dated events per kind."
                     % results["n_usable"])
    return "\n".join(lines)
