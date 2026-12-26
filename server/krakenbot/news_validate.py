"""Replay/shadow validation of the webintel news features (PAPER ONLY, offline).

The webintel pipeline publishes per-pair news scores with ``validated:
False``. This module is the validation step that contract requires before
those scores may carry weight in the paper decision path. It runs two
independent checks against the cached OHLC (``~/cios/data/ohlc``) and the
webintel time series (``~/cios/state/kraken-intel/webintel-history.jsonl``):

1. Forward-return hit rate: for each news snapshot and each pair with a
   non-trivial score, does the sign of the news score predict the sign of
   the forward return (1 h / 4 h / 24 h)? Reports n, hits, hit rate, the
   mean signed return and the Pearson correlation per horizon.
2. Replay comparison (the stronger test): the same bars are replayed twice
   with ``krakenbot.replay.portfolio_replay`` -- once with the plain
   technical ensemble score, once with the validated news term applied
   exactly as the paper worker applies it (``news_signal.apply_to_score``,
   weight 0.10, cap 0.10). Fresh ``SignalFilter`` / ``PaperPolicy``
   instances are used for each run so no state leaks between them. The
   news scores are forward-filled from the last snapshot at or before each
   bar; bars before the first snapshot get no news term. No look-ahead:
   a bar only ever sees news published at or before its own close.

Pass criteria (pre-declared here, not tuned after the fact):

* ``MIN_OBS`` (>= 20) scored observations at the 4 h horizon;
* 4 h hit rate > 0.50 and mean signed 4 h return > 0 (the news points the
  right way on average);
* replay: the news version does not lose vs baseline (PnL within a $5
  tolerance, win rate within 0.02) and it changes at least one entry
  decision (otherwise the signal is too weak/sparse to matter and the
  verdict is inconclusive, not validated).

On PASS the verdict is written to
``~/cios/state/kraken-news-validation.json`` and a ``research.webintel``
message carrying the current coins is published with ``validated: True``
so ``decision_feedback.build_hints`` records weight 0.1 and the paper
worker (via ``news_signal.load_news``) may apply the term. On FAIL or on
insufficient data the verdict is ``validated: False`` and the news stays
at zero weight -- the wiring is inert, never a guess.

Nothing here touches .env, keys, the paper/live switch, hard limits,
live code or orders. Pure stdlib, no network (it reads cached OHLC and
the on-disk news history only).

  python -m krakenbot.news_validate [--no-publish] [--out PATH]
"""

from __future__ import annotations

import json
import math
import os
import sys
import time
from pathlib import Path

from . import bus, replay as R
from .news_signal import NEWS_CAP, NEWS_WEIGHT, adjust_score, apply_to_score, validation_path
from .paper_policy import PaperPolicy
from .signal_filter import SignalFilter

HOME = Path.home()
BOT_DIR = Path(os.environ.get("KRAKEN_DIR", Path(__file__).resolve().parent.parent))
CIOS = Path(os.environ.get("CIOS_ROOT", HOME / "cios"))
STATE = Path(os.environ.get("CIOS_STATE", CIOS / "state"))
OHLC = Path(os.environ.get("CIOS_EVOLVE_DATA", CIOS / "data")) / "ohlc"
HISTORY = Path(os.environ.get("KRAKEN_INTEL_DIR", STATE / "kraken-intel")) / "webintel-history.jsonl"

# Pre-declared pass criteria (see module docstring).
MIN_OBS = 20
MIN_ABS_SCORE = 0.05
MIN_HIT_RATE_4H = 0.50
REPLAY_PNL_TOLERANCE = 5.0      # dollars on a $100k book
REPLAY_WIN_RATE_TOLERANCE = 0.02
HORIZONS = (3600, 14400, 86400)
RETURN_EPS = 0.0005             # forward moves smaller than this are noise, not a call


def load_history(path=None):
    """[(ts, {pair: score})] from the webintel time series, time-ordered."""
    path = Path(path) if path else HISTORY
    out = []
    try:
        lines = path.read_text().splitlines()
    except Exception:
        return out
    for ln in lines:
        try:
            d = json.loads(ln)
            coins = {}
            for pair, c in (d.get("coins") or {}).items():
                try:
                    coins[pair] = float(c.get("score"))
                except (TypeError, ValueError, AttributeError):
                    continue
            out.append((float(d["ts"]), coins))
        except (TypeError, ValueError, KeyError):
            continue
    out.sort(key=lambda x: x[0])
    return out


def load_closes(ohlc_dir=None, pairs=None):
    """{pair: [(ts, close), ...]} from the cached 5 m OHLC CSVs."""
    root = Path(ohlc_dir) if ohlc_dir else OHLC
    data = R.load_dir(root, pairs=pairs)
    closes = {}
    for pair, (rows5, _rows15) in data.items():
        closes[pair] = [(int(r[0]), float(r[4])) for r in rows5]
    return closes


def _close_at(closes, ts):
    """First close at or after ts, or None. ``closes`` is [(ts, close), ...] sorted."""
    lo, hi = 0, len(closes)
    while lo < hi:
        mid = (lo + hi) // 2
        if closes[mid][0] < ts:
            lo = mid + 1
        else:
            hi = mid
    return closes[lo][1] if lo < len(closes) else None


def _pearson(xs, ys):
    n = len(xs)
    if n < 3:
        return None
    mx = sum(xs) / n
    my = sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    syy = sum((y - my) ** 2 for y in ys)
    if sxx <= 0 or syy <= 0:
        return None
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    return round(sxy / math.sqrt(sxx * syy), 4)


def hit_rate_analysis(history, closes_by_pair, horizons=HORIZONS, min_abs=MIN_ABS_SCORE):
    """Per-horizon forward-return hit rates for the news scores.

    Returns {horizon_s: {n, hits, hit_rate, mean_signed_return, corr}} plus
    an ``observations`` count. An observation is one (snapshot, pair) with
    |score| >= min_abs and a measurable forward move.
    """
    per_h = {h: {"scores": [], "rets": [], "hits": 0, "n": 0} for h in horizons}
    for ts, coins in history:
        for pair, score in coins.items():
            if abs(score) < min_abs:
                continue
            closes = closes_by_pair.get(pair)
            if not closes:
                continue
            base = _close_at(closes, ts)
            if base is None or base <= 0:
                continue
            for h in horizons:
                px = _close_at(closes, ts + h)
                if px is None:
                    continue
                ret = px / base - 1.0
                if abs(ret) < RETURN_EPS:
                    continue
                d = per_h[h]
                d["n"] += 1
                d["scores"].append(score)
                d["rets"].append(ret)
                if (score > 0 and ret > 0) or (score < 0 and ret < 0):
                    d["hits"] += 1
    out = {}
    total = 0
    for h, d in per_h.items():
        n = d["n"]
        total = max(total, n)
        signed = [s * r for s, r in zip(d["scores"], d["rets"])]
        out[h] = {
            "n": n,
            "hits": d["hits"],
            "hit_rate": round(d["hits"] / n, 4) if n else None,
            "mean_signed_return": round(sum(signed) / n, 6) if n else None,
            "corr": _pearson(d["scores"], d["rets"]),
        }
    out["observations"] = total
    return out


def news_at(history, ts, pair):
    """Latest news score for a pair at or before ts (forward-fill), or None."""
    score = None
    for sts, coins in history:
        if sts > ts:
            break
        if pair in coins:
            score = coins[pair]
    return score


def _fresh_replay_parts(c):
    """Fresh filter + policy + entry filter/hook for one replay run."""
    sf = SignalFilter()
    ef, hook = R.signal_filter_adapter(sf)
    pol = PaperPolicy(c)
    return ef, hook, pol


def replay_comparison(ohlc_dir=None, history=None, c=None, min_conf=0.62,
                      weight=NEWS_WEIGHT, cap=NEWS_CAP):
    """Baseline vs news-adjusted replay on the window the news history covers.

    Returns {"baseline", "news", "decisions_changed", "window", "pairs",
    "bars"}. The two runs differ only in the score term: the news run
    applies ``news_signal.apply_to_score`` to every bar.
    """
    history = list(history) if history is not None else load_history()
    if not history:
        return {"error": "no_news_history"}
    c = c or R.default_config(min_conf=min_conf)
    t0 = history[0][0]
    pairs = sorted({p for _, coins in history for p in coins})
    data = R.load_dir(Path(ohlc_dir) if ohlc_dir else OHLC, pairs=pairs)
    pairs = sorted(data)
    if not pairs:
        return {"error": "no_ohlc_for_news_pairs"}
    closes = {p: [float(r[4]) for r in rows5] for p, (rows5, _r15) in data.items()}
    t1 = max(r[0] for rows5, _r15 in data.values() for r in rows5)
    base_feats, news_feats = {}, {}
    decisions_changed = 0
    bars = 0
    for pair, (rows5, rows15) in data.items():
        feats = R.bar_features(rows5, rows15, t0=t0, t1=t1, fng=50.0)
        adj = []
        for f in feats:
            bars += 1
            ns = news_at(history, f["ts"], pair)
            snap = {"coins": {pair: ns}, "validated": True, "weight": weight, "ts": f["ts"]}
            g = dict(f)
            g["score"], _adj, _ns, g["why"] = apply_to_score(f["score"], f["why"], snap, pair)
            if (f["score"] < min_conf) != (g["score"] < min_conf):
                decisions_changed += 1
            adj.append(g)
        base_feats[pair] = feats
        news_feats[pair] = adj
    ef, hook, pol = _fresh_replay_parts(c)
    baseline = R.portfolio_replay(base_feats, closes, c, entry_filter=ef, loss_hook=hook, policy=pol)
    ef, hook, pol = _fresh_replay_parts(c)
    news = R.portfolio_replay(news_feats, closes, c, entry_filter=ef, loss_hook=hook, policy=pol)
    for res in (baseline, news):
        res.pop("list", None)
    return {
        "baseline": baseline,
        "news": news,
        "decisions_changed": decisions_changed,
        "window": {"from_ts": t0, "to_ts": t1, "pairs": pairs},
        "bars": bars,
    }


def evaluate(hit, replay):
    """Apply the pre-declared pass criteria. Returns (validated, reasons)."""
    reasons = []
    h4 = (hit or {}).get(14400) or {}
    n = h4.get("n") or 0
    if n < MIN_OBS:
        reasons.append(f"insufficient_data: {n} 4h observations < {MIN_OBS}")
        return False, reasons
    hr = h4.get("hit_rate")
    if hr is None or hr <= MIN_HIT_RATE_4H:
        reasons.append(f"hit_rate_4h {hr} <= {MIN_HIT_RATE_4H}")
    msr = h4.get("mean_signed_return")
    if msr is None or msr <= 0:
        reasons.append(f"mean_signed_return_4h {msr} <= 0")
    if replay.get("error"):
        reasons.append(f"replay_error: {replay['error']}")
        return False, reasons
    base = replay["baseline"]
    new = replay["news"]
    if new["pnl"] < base["pnl"] - REPLAY_PNL_TOLERANCE:
        reasons.append(f"replay_pnl {new['pnl']} < baseline {base['pnl']} - {REPLAY_PNL_TOLERANCE}")
    if new["win_rate"] < base["win_rate"] - REPLAY_WIN_RATE_TOLERANCE:
        reasons.append(f"replay_win_rate {new['win_rate']} < baseline {base['win_rate']} - {REPLAY_WIN_RATE_TOLERANCE}")
    if replay["decisions_changed"] < 1:
        reasons.append("inconclusive: news changed no entry decision in replay")
    return (not reasons), reasons


def run_validation(publish=True, ohlc_dir=None, history_path=None, out_path=None,
                   state_dir=None, bus_root=None, now=None):
    """Run both checks, write the verdict, and (on PASS) publish validated webintel."""
    now = time.time() if now is None else float(now)
    history = load_history(history_path)
    pairs = sorted({p for _, coins in history for p in coins})
    closes = load_closes(ohlc_dir, pairs=pairs or None)
    hit = hit_rate_analysis(history, closes)
    replay = replay_comparison(ohlc_dir, history)
    validated, reasons = evaluate(hit, replay)
    record = {
        "validated": bool(validated),
        "weight": NEWS_WEIGHT if validated else 0.0,
        "ts": now,
        "method": "replay+forward_return",
        "criteria": {
            "min_obs": MIN_OBS, "min_hit_rate_4h": MIN_HIT_RATE_4H,
            "replay_pnl_tolerance": REPLAY_PNL_TOLERANCE,
            "replay_win_rate_tolerance": REPLAY_WIN_RATE_TOLERANCE,
            "weight": NEWS_WEIGHT, "cap": NEWS_CAP,
        },
        "hit_rate": {str(k): v for k, v in hit.items()},
        "replay": {k: v for k, v in replay.items() if k not in ("baseline", "news")}
                   | {"baseline_pnl": (replay.get("baseline") or {}).get("pnl"),
                      "baseline_trades": (replay.get("baseline") or {}).get("trades"),
                      "baseline_win_rate": (replay.get("baseline") or {}).get("win_rate"),
                      "news_pnl": (replay.get("news") or {}).get("pnl"),
                      "news_trades": (replay.get("news") or {}).get("trades"),
                      "news_win_rate": (replay.get("news") or {}).get("win_rate")},
        "reasons": reasons,
        "history_snapshots": len(history),
    }
    path = validation_path(state_dir)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(record, indent=1, sort_keys=True))
    tmp.replace(path)
    published = None
    if validated and publish:
        try:
            latest = bus.latest("research.webintel", root=bus_root)
            if latest:
                payload = dict(latest["payload"])
                payload["validated"] = True
                published = bus.publish("research.webintel", "research", payload, root=bus_root)
        except Exception as e:  # a failed publish must not fake a pass
            published = None
            record["publish_error"] = type(e).__name__
            tmp.write_text(json.dumps(record, indent=1, sort_keys=True))
            tmp.replace(path)
    if out_path:
        op = Path(out_path)
        op.parent.mkdir(parents=True, exist_ok=True)
        op.write_text(json.dumps(record, indent=1, sort_keys=True))
    return {"validated": bool(validated), "reasons": reasons, "record_path": str(path),
            "published_id": published, "record": record}


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    os.environ["LIVE_TRADING"] = "false"
    os.environ["EXECUTE_ORDERS"] = "false"
    out = None
    if "--out" in argv:
        out = argv[argv.index("--out") + 1]
    res = run_validation(publish="--no-publish" not in argv, out_path=out)
    print(json.dumps({"validated": res["validated"], "reasons": res["reasons"],
                      "published_id": res["published_id"], "record": res["record_path"]}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
