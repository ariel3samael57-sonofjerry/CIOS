"""Nightly paper strategy research (PAPER ONLY, light).

  python -m krakenbot.research audit     # signal false-positive audit -> lessons/insights
  python -m krakenbot.research run       # candidates -> validation -> shadow -> promotion
  python -m krakenbot.research all       # both (what the nightly cron runs)

Pipeline:
 1. Load the last `days` of cached 5m/15m OHLC (~/cios/data/ohlc, refreshed by evolve).
 2. Generate candidates around the incumbent paper params: neighbourhood mutations,
    a few random draws, lesson-driven variants from the false-positive audit and,
    optionally, up to 3 variants proposed by the free easy-tier AI (it only sees
    numbers: the param names/bounds and validation stats - no keys, no account data).
 3. Walk-forward validation: the week is split into 3 consecutive windows; every
    candidate is replayed on each window with fees + slippage, open positions are
    marked to market. Overfitting guards: >= MIN_TRADES total and >= 3 per window,
    must beat the incumbent in >= 2 of 3 windows AND in total, drawdown not worse.
 4. Winners go to SHADOW: they are re-scored only on bars that arrive after they
    were nominated (data they never saw), side by side with the incumbent.
 5. Promotion: after >= 48 h of shadow data with >= 8 shadow trades, a shadow that
    still beats the incumbent is written to data/paper_params.json (the paper worker
    hot-reloads it). Previous params are backed up to ~/cios/backups.

Never touches .env, keys, the paper/live switch, hard limits, live code or orders.
"""

from __future__ import annotations

import json
import os
import random
import subprocess
import sys
import time
from pathlib import Path

from . import replay as R
from .paper_policy import DEFAULTS as POLICY_DEFAULTS, PaperPolicy, load_params
from .signal_filter import DEFAULTS as FILTER_DEFAULTS, SignalFilter

HOME = Path.home()
BOT_DIR = Path(os.environ.get("KRAKEN_DIR", Path(__file__).resolve().parent.parent))
CIOS = Path(os.environ.get("CIOS_ROOT", HOME / "cios"))
STATE = Path(os.environ.get("CIOS_STATE", CIOS / "state"))
KNOWLEDGE = Path(os.environ.get("CIOS_KNOWLEDGE", CIOS / "knowledge"))
BACKUPS = Path(os.environ.get("CIOS_BACKUPS", CIOS / "backups"))
OHLC = Path(os.environ.get("CIOS_EVOLVE_DATA", CIOS / "data")) / "ohlc"
META = Path(os.environ.get("CIOS_EVOLVE_DATA", CIOS / "data")) / "meta.json"
PARAMS = BOT_DIR / "data" / "paper_params.json"
MINS = BOT_DIR / "data" / "asset_minimums.json"
LEADERBOARD = STATE / "krakenbot-leaderboard.json"
HISTORY = STATE / "krakenbot-research-history.jsonl"
SHADOW = STATE / "krakenbot-shadow.json"
INSIGHTS = STATE / "trading-insights.json"
LESSONS = KNOWLEDGE / "trading-lessons.md"
RESEARCH_MD = KNOWLEDGE / "krakenbot-research.md"
MODEL_BIN = CIOS / "bin" / "cios-model"

MIN_TRADES = 15
MIN_WINDOW_TRADES = 3
SHADOW_MIN_S = 48 * 3600
SHADOW_MIN_TRADES = 8
SHADOW_MAX_AGE_S = 7 * 86400
MAX_SHADOWS = 3
START_CASH = 100000.0

# Search space. Hard limits (risk, max_pos, max_positions, daily_loss, fee) are NOT here.
BOUNDS = {
    "signal_filter": {
        "atr_min": (0.0015, 0.006), "range_min": (0.006, 0.025), "mom15_min": (0.0, 0.025),
        "loss_cooldown": (0, 4 * 3600), "streak": (0, 6), "streak_pause": (0, 4 * 3600),
        "pair_n": (0, 6), "pair_pause": (3600, 24 * 3600),
    },
    "policy": {
        "min_net_profit": (0.001, 0.008), "arm_buffer": (0.001, 0.01), "trail": (0.003, 0.015),
        "catastrophic_stop": (0.04, 0.15), "max_hold_s": (12 * 3600, 168 * 3600),
        "winner_gain": (0.0, 80.0),
        # Aggressive framework (2026-12-01). risk_pct is capped at the hard
        # 1% config risk; ATR multiples evolve inside sane bands.
        "atr_stop_mult": (0.5, 4.0), "atr_target_mult": (1.5, 8.0),
        "risk_pct": (0.002, 0.01), "max_total_exposure": (0.3, 0.9),
        "max_corr_positions": (1, 3),
    },
}
INT_KEYS = {"loss_cooldown", "streak", "streak_pause", "pair_n", "pair_pause", "max_hold_s",
            "max_corr_positions"}


def _atomic(path, text):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(text)
    os.replace(tmp, path)


def _read_json(path, default):
    try:
        return json.loads(Path(path).read_text())
    except Exception:
        return default


def clip_params(params):
    out = {"signal_filter": {}, "policy": {}}
    for grp, b in BOUNDS.items():
        src = (params or {}).get(grp) or {}
        for k, (lo, hi) in b.items():
            if k not in src:
                continue
            try:
                v = float(src[k])
            except (TypeError, ValueError):
                continue
            v = min(hi, max(lo, v))
            out[grp][k] = int(round(v)) if k in INT_KEYS else round(v, 6)
    return out


def incumbent():
    pid, fp, pp, _ = load_params(PARAMS)
    sf = dict(FILTER_DEFAULTS); sf.update(fp)
    po = {k: POLICY_DEFAULTS[k] for k in BOUNDS["policy"]}; po.update({k: v for k, v in pp.items() if k in po})
    return {"id": pid if pid != "default" else "v1.1.0-default", "signal_filter": sf, "policy": po}


def mutate(base, rng, scale=0.25):
    cand = {"signal_filter": dict(base["signal_filter"]), "policy": dict(base["policy"])}
    grp = rng.choice(list(BOUNDS))
    keys = rng.sample(list(BOUNDS[grp]), k=min(2, len(BOUNDS[grp])))
    for k in keys:
        lo, hi = BOUNDS[grp][k]
        cur = float(cand[grp].get(k, (lo + hi) / 2))
        cand[grp][k] = cur + rng.uniform(-scale, scale) * (hi - lo)
    return clip_params(cand)


def random_cand(rng):
    return clip_params({g: {k: rng.uniform(lo, hi) for k, (lo, hi) in b.items()} for g, b in BOUNDS.items()})


def lesson_variants(base, audit):
    """Deterministic variants pointed at by the false-positive audit."""
    out = []
    worst = (audit or {}).get("worst_conditions") or []
    names = " ".join(w.get("condition", "") for w in worst)
    sf = base["signal_filter"]
    if "atr_pct" in names or "range20" in names:
        out.append(clip_params({"signal_filter": dict(sf, atr_min=sf["atr_min"] * 1.15, range_min=sf["range_min"] * 1.15),
                                "policy": base["policy"]}))
    if "mom15" in names:
        out.append(clip_params({"signal_filter": dict(sf, mom15_min=sf["mom15_min"] + 0.005), "policy": base["policy"]}))
    po = base["policy"]
    out.append(clip_params({"signal_filter": sf, "policy": dict(po, trail=po["trail"] * 1.5)}))
    out.append(clip_params({"signal_filter": sf, "policy": dict(po, max_hold_s=po["max_hold_s"] / 2)}))
    return out


def ai_variants(base, board, timeout=90):
    """Optional easy-tier AI proposals. Sends numbers only; output is clipped to BOUNDS."""
    if os.environ.get("KRAKENBOT_RESEARCH_AI", "1") in ("0", "off", "false", "no") or not MODEL_BIN.exists():
        return []
    brief = {
        "task": "Propose up to 3 parameter variants for a long-only crypto paper strategy. "
                "Reply with ONLY a JSON list of objects shaped like the incumbent.",
        "incumbent": {"signal_filter": base["signal_filter"], "policy": base["policy"]},
        "bounds": BOUNDS,
        "recent_leaderboard": [{k: e.get(k) for k in ("score", "trades", "win_rate", "signal_filter", "policy")}
                               for e in (board or [])[:5]],
        "notes": "Round-trip taker fees 0.52% + slippage; most losses were fee-sized; "
                 "false positives cluster in low ATR / weak 15m trend.",
    }
    env = {k: v for k, v in os.environ.items()
           if not any(s in k.lower() for s in ("kraken", "wallet", "private_key", "api_secret"))}
    env.update(CIOS_BACKEND_CHAIN=os.environ.get("CIOS_RESEARCH_CHAIN", "cloudflare,pollinations,local"),
               LIVE_TRADING="false", EXECUTE_ORDERS="false")
    try:
        p = subprocess.run([str(MODEL_BIN)], input=json.dumps(brief), capture_output=True, text=True,
                           timeout=timeout, env=env)
        txt = p.stdout or ""
        i, k = txt.find("["), txt.rfind("]")
        items = json.loads(txt[i:k + 1]) if i >= 0 and k > i else []
    except Exception:
        return []
    out = []
    for it in items[:3]:
        if isinstance(it, dict):
            c = clip_params(it)
            for g in ("signal_filter", "policy"):
                merged = dict(base[g]); merged.update(c[g]); c[g] = merged
            out.append(c)
    return out


# ---- evaluation -------------------------------------------------------------

def load_data(days=7, now=None):
    now = time.time() if now is None else now
    meta = _read_json(META, {})
    uni = meta.get("pairs") or None
    data = R.load_dir(OHLC, pairs=uni)
    t0 = now - days * 86400
    feats, closes = {}, {}
    for p, (r5, r15) in data.items():
        fs = R.bar_features(r5, r15, t0=t0)
        if fs:
            feats[p] = fs
            closes[p] = [float(r[4]) for r in r5]
    return feats, closes, dict(meta.get("slippage") or {})


def windows(feats, n=3, start=None):
    ts = [f["ts"] for v in feats.values() for f in v if start is None or f["ts"] >= start]
    if not ts:
        return []
    t0, t1 = min(ts), max(ts) + 1
    out = []
    for k in range(n):
        lo, hi = t0 + (t1 - t0) * k / n, t0 + (t1 - t0) * (k + 1) / n
        out.append({p: [f for f in v if lo <= f["ts"] < hi] for p, v in feats.items()})
    return out


def evaluate(params, feats, closes, slip, mins, c=None):
    c = c or R.default_config()
    sf = SignalFilter(params=params["signal_filter"])
    ef, hook = R.signal_filter_adapter(sf)
    pol = PaperPolicy(c, params=params["policy"], mins=mins, slippage=slip)
    s = R.portfolio_replay(feats, closes, c, entry_filter=ef, loss_hook=hook, policy=pol,
                           slippage=slip, start_cash=START_CASH)
    return {k: s[k] for k in ("trades", "pnl", "win_rate", "expectancy_pct", "profit_factor",
                              "gross_win", "gross_loss", "fees",
                              "unrealized", "total_incl_unrealized", "max_drawdown_marked", "avg_hold_h",
                              "open_losing_capital", "exit_reasons")}


def validate(params, wins, closes, slip, mins):
    per = [evaluate(params, w, closes, slip, mins) for w in wins]
    total = sum(p["total_incl_unrealized"] for p in per)
    trades = sum(p["trades"] for p in per)
    mdd = max([p["max_drawdown_marked"] for p in per] or [0.0])
    score = total / START_CASH * 100 - 20 * mdd * 100 / 100
    # Perception axes (forex #878 parity): exact pooled PF + expectancy for
    # the all-axes promotion comparison in beats().
    wins_usd = sum(p["win_rate"] * p["trades"] for p in per)
    gw = sum(p.get("gross_win", 0.0) for p in per)
    gl = sum(p.get("gross_loss", 0.0) for p in per)
    pf = round(gw / gl, 3) if gl > 0 else (float("inf") if gw > 0 else 0.0)
    expectancy = round(sum(p["expectancy_pct"] * p["trades"] for p in per) / trades, 4) if trades else 0.0
    return {"windows": per, "total": round(total, 2), "trades": trades, "mdd": mdd,
            "win_rate": round(wins_usd / trades, 4) if trades else 0.0,
            "profit_factor": pf, "expectancy": expectancy,
            "score": round(score, 5)}


def beats(cand, inc):
    """Overfitting guards + must beat the incumbent out of sample."""
    if cand["trades"] < MIN_TRADES:
        return False, "too_few_trades"
    if any(w["trades"] < MIN_WINDOW_TRADES for w in cand["windows"]):
        return False, "thin_window"
    better = sum(1 for a, b in zip(cand["windows"], inc["windows"])
                 if a["total_incl_unrealized"] > b["total_incl_unrealized"])
    if better < 2:
        return False, "not_better_in_2_of_3_windows"
    if cand["total"] <= inc["total"]:
        return False, "not_better_total"
    if cand["mdd"] > inc["mdd"] * 1.25 + 0.002:
        return False, "worse_drawdown"
    # Perception gate (forex #878 parity): the candidate must beat the
    # incumbent on every perception axis, not just total PnL. Applied when
    # both sides carry perception metrics (validate() always emits them).
    if not all(k in cand and k in inc for k in ("profit_factor", "expectancy", "win_rate")):
        return True, "ok"
    from .perception import beats_current
    cand_m = {"net": cand["total"], "profit_factor": cand.get("profit_factor", 0.0),
              "win_rate": cand.get("win_rate", 0.0) * 100.0, "expectancy": cand.get("expectancy", 0.0)}
    inc_m = {"net": inc["total"], "profit_factor": inc.get("profit_factor", 0.0),
             "win_rate": inc.get("win_rate", 0.0) * 100.0, "expectancy": inc.get("expectancy", 0.0)}
    ok, axes = beats_current(cand_m, inc_m)
    if not ok:
        return False, "perception_axes:" + ",".join(axes)
    return True, "ok"


def _cid(params):
    import hashlib
    return "c-" + hashlib.sha1(json.dumps(params, sort_keys=True).encode()).hexdigest()[:10]


def perception_variants(base):
    """Candidates seeded by closed-trade perception analysis (forex #878 parity).

    Reads the live journal, computes winner/loser perception stats, and
    applies the bounded suggestions as policy variants. Analysis failures
    yield no candidates (never blocks research).
    """
    try:
        from .perception import analyze_journal, suggestions
        stats = analyze_journal(BOT_DIR / "data" / "journal.jsonl")
        sug = suggestions(stats, base.get("policy") or {})
        if not sug.get("policy"):
            return []
        cand = {"signal_filter": dict(base["signal_filter"]), "policy": dict(base["policy"])}
        cand["policy"].update(sug["policy"])
        return [clip_params(cand)]
    except Exception:
        return []


def run_research(n_mut=16, n_rand=4, seed=None, now=None, use_ai=True):
    now = time.time() if now is None else now
    rng = random.Random(seed if seed is not None else int(now // 86400))
    feats, closes, slip = load_data(now=now)
    if not feats:
        return {"status": "no_data"}
    mins = _read_json(MINS, {})
    wins = windows(feats)
    inc = incumbent()
    inc_val = validate(inc, wins, closes, slip, mins)
    audit = (_read_json(INSIGHTS, {}) or {}).get("signal_audit") or {}
    board = _read_json(LEADERBOARD, {}).get("entries") or []
    cands = [mutate(inc, rng) for _ in range(n_mut)] + [random_cand(rng) for _ in range(n_rand)]
    cands += lesson_variants(inc, audit)
    cands += perception_variants(inc)
    cands += [{"signal_filter": e["signal_filter"], "policy": e["policy"]} for e in board[:3]
              if e.get("signal_filter")]
    if use_ai:
        cands += ai_variants(inc, board)
    results = []
    seen = set()
    for c in cands:
        cid = _cid(c)
        if cid in seen:
            continue
        seen.add(cid)
        v = validate(c, wins, closes, slip, mins)
        ok, why = beats(v, inc_val)
        results.append(dict(id=cid, signal_filter=c["signal_filter"], policy=c["policy"], ok=ok, why=why,
                            score=v["score"], total=v["total"], trades=v["trades"], win_rate=v["win_rate"],
                            mdd=v["mdd"], ts=now))
    results.sort(key=lambda r: -r["score"])
    # shadow stage
    shadows = _read_json(SHADOW, {"shadows": []}).get("shadows") or []
    shadows = [s for s in shadows if now - s["nominated_ts"] < SHADOW_MAX_AGE_S]
    shadow_ids = {s["id"] for s in shadows}
    for r in results:
        if r["ok"] and r["id"] not in shadow_ids and len(shadows) < MAX_SHADOWS:
            shadows.append({"id": r["id"], "signal_filter": r["signal_filter"], "policy": r["policy"],
                            "nominated_ts": now, "validation": {k: r[k] for k in ("score", "total", "trades", "win_rate", "mdd")}})
            shadow_ids.add(r["id"])
    promoted = None
    shadow_report = []
    for s in shadows:
        fwd = {p: [f for f in v if f["ts"] >= s["nominated_ts"]] for p, v in feats.items()}
        span = max([f["ts"] for v in fwd.values() for f in v] or [s["nominated_ts"]]) - s["nominated_ts"]
        if span <= 0:
            shadow_report.append({"id": s["id"], "status": "waiting", "span_h": 0})
            continue
        sv = evaluate(s, fwd, closes, slip, mins)
        iv = evaluate(inc, fwd, closes, slip, mins)
        st = {"id": s["id"], "span_h": round(span / 3600, 1), "shadow": sv, "incumbent": iv}
        if span >= SHADOW_MIN_S and sv["trades"] >= SHADOW_MIN_TRADES:
            if sv["total_incl_unrealized"] > iv["total_incl_unrealized"] and \
                    sv["max_drawdown_marked"] <= iv["max_drawdown_marked"] * 1.25 + 0.002 and promoted is None:
                promoted = s
                st["status"] = "promoted"
            else:
                st["status"] = "rejected_in_shadow"
        else:
            st["status"] = "shadowing"
        shadow_report.append(st)
    shadows = [s for s in shadows if not any(r["id"] == s["id"] and r.get("status") in ("promoted", "rejected_in_shadow")
                                             for r in shadow_report)]
    if promoted:
        promote(promoted, now)
    # leaderboard + history
    entries = {e["id"]: e for e in board}
    for r in results[:10]:
        entries[r["id"]] = r
    top = sorted(entries.values(), key=lambda e: -e.get("score", -1e9))[:20]
    _atomic(LEADERBOARD, json.dumps({"updated": now, "incumbent": {"id": inc["id"], **{k: inc_val[k] for k in ("score", "total", "trades", "win_rate", "mdd")}},
                                     "entries": top}, indent=1, default=str))
    _atomic(SHADOW, json.dumps({"updated": now, "shadows": shadows}, indent=1, default=str))
    summary = {"ts": now, "candidates": len(results), "passed_validation": sum(r["ok"] for r in results),
               "incumbent": inc["id"], "incumbent_val": {k: inc_val[k] for k in ("score", "total", "trades", "win_rate", "mdd")},
               "best": {k: results[0][k] for k in ("id", "score", "total", "trades", "win_rate", "why")} if results else None,
               "shadows": [{k: s.get(k) for k in ("id", "status", "span_h")} for s in shadow_report],
               "promoted": promoted["id"] if promoted else None}
    HISTORY.parent.mkdir(parents=True, exist_ok=True)
    with HISTORY.open("a") as fh:
        fh.write(json.dumps(summary, default=str) + "\n")
    write_research_md(summary, results, shadow_report)
    return summary


def promote(s, now):
    BACKUPS.mkdir(parents=True, exist_ok=True)
    if PARAMS.exists():
        stamp = time.strftime("%Y%m%dT%H%M%S", time.localtime(now))
        (BACKUPS / ("paper_params-%s.json" % stamp)).write_text(PARAMS.read_text())
    _atomic(PARAMS, json.dumps({"id": s["id"], "promoted_ts": now, "signal_filter": s["signal_filter"],
                                "policy": s["policy"], "note": "promoted by krakenbot.research after shadow"},
                               indent=1, sort_keys=True))


def write_research_md(summary, results, shadow_report):
    lines = ["# Krakenbot paper research (auto-generated)", "",
             "Updated %s. Paper only. Candidates are scored on 3 walk-forward windows with fees,"
             " slippage and open positions marked to market." % time.strftime("%Y-%m-%d %H:%M %Z"), "",
             "- Incumbent: `%s` total %.2f USD over %d trades, win rate %.1f%%." % (
                 summary["incumbent"], summary["incumbent_val"]["total"], summary["incumbent_val"]["trades"],
                 summary["incumbent_val"]["win_rate"] * 100),
             "- Candidates tested: %d, passed validation: %d." % (summary["candidates"], summary["passed_validation"]),
             "- Promoted this run: %s." % (summary["promoted"] or "none"), "", "## Top candidates", "",
             "| id | score | total USD | trades | win rate | result |", "|---|---|---|---|---|---|"]
    for r in results[:8]:
        lines.append("| %s | %.4f | %.2f | %d | %.1f%% | %s |" % (r["id"], r["score"], r["total"], r["trades"],
                                                                r["win_rate"] * 100, r["why"]))
    lines += ["", "## Shadow candidates", ""]
    for s in shadow_report or [{"id": "none", "status": "-", "span_h": 0}]:
        lines.append("- %s: %s (%s h of unseen data)" % (s["id"], s.get("status"), s.get("span_h")))
    _atomic(RESEARCH_MD, "\n".join(lines) + "\n")


# ---- false-positive audit -------------------------------------------------------

def audit(days=7, now=None):
    """Precision / false-positive rate per signal component and per condition."""
    import datetime
    try:
        from zoneinfo import ZoneInfo
        et = ZoneInfo("America/New_York")
    except Exception:  # pragma: no cover
        et = datetime.timezone.utc
    now = time.time() if now is None else now
    feats, closes, slip = load_data(days=days, now=now)
    c = R.default_config()
    rows = []
    for p, fs in feats.items():
        cl = closes[p]
        for f in fs:
            net, why, n = R.simulate_exit(cl, f["i"], c)
            if net is None:
                continue
            rows.append((p, f, net - 2 * slip.get(p, 0.0005)))

    def stat(sel):
        n = len(sel)
        if not n:
            return None
        tp = sum(1 for _, _, net in sel if net > 0)
        return {"n": n, "precision": round(tp / n, 4), "fp_rate": round(1 - tp / n, 4),
                "avg_net_pct": round(sum(net for _, _, net in sel) / n * 100, 4)}

    sig = [r for r in rows if r[1]["score"] >= c.min_conf]
    comps = {k: stat([r for r in rows if k in r[1]["why"]]) for k in R.COMPONENTS}
    flags = {k: stat([r for r in rows if r[1]["flags"].get(k)]) for k in R.SHADOW_FLAGS}
    buckets = {
        "atr_pct": (lambda f: f["snap"].get("atr_pct"), [0, .002, .003, .004, .006, .01, 1]),
        "range20": (lambda f: f["a"]["range"], [0, .008, .012, .02, .04, 1]),
        "mom15": (lambda f: f["b"]["mom"], [-1, 0, .005, .01, .02, 1]),
        "z": (lambda f: f["a"]["z"], [-9, 0, 1, 1.5, 2, 2.5, 9]),
        "rsi": (lambda f: f["snap"].get("rsi"), [0, 50, 60, 70, 80, 101]),
        "macd_hist_sign": (lambda f: f["snap"].get("macd_hist"), [-1e18, 0, 1e18]),
        "hour_et": (lambda f: datetime.datetime.fromtimestamp(f["ts"], et).hour, [0, 4, 8, 12, 16, 20, 24]),
        "slippage": (lambda f: None, []),
    }
    cond = {}
    for name, (key, edges) in buckets.items():
        out = []
        for lo, hi in zip(edges, edges[1:]):
            s = stat([r for r in sig if key(r[1]) is not None and lo <= key(r[1]) < hi])
            if s:
                out.append(dict(s, bucket="[%g, %g)" % (lo, hi)))
        if out:
            cond[name] = out
    per_pair = {p: stat([r for r in sig if r[0] == p]) for p in feats}
    base = stat(sig) or {"fp_rate": 0}
    worst = []
    for name, bs in cond.items():
        for b in bs:
            if b["n"] >= 50:
                worst.append({"condition": "%s %s" % (name, b["bucket"]), "n": b["n"], "fp_rate": b["fp_rate"],
                              "avg_net_pct": b["avg_net_pct"]})
    worst.sort(key=lambda w: -w["fp_rate"])
    res = {"generated": now, "days": days, "bars": len(rows), "entry_signals": stat(sig),
           "all_bars": stat(rows), "components": comps, "shadow_flags": flags, "conditions": cond,
           "per_pair": per_pair, "worst_conditions": worst[:8],
           "label": "signal is a true positive if the paper exit rules (sl/tp/trail, 4 h cap) "
                    "close it at a net profit after 0.52% round-trip fees and slippage"}
    return res


def write_audit(res):
    ins = _read_json(INSIGHTS, {})
    ins["signal_audit"] = res
    _atomic(INSIGHTS, json.dumps(ins, indent=1, default=str) + "\n")
    start, end = "<!-- signal-audit:start -->", "<!-- signal-audit:end -->"
    es = res["entry_signals"] or {}
    lines = [start, "## Signal false-positive audit (auto, %s)" % time.strftime("%Y-%m-%d"), "",
             "Label: %s." % res["label"], "",
             "- Entry signals (score >= 0.62): %s, precision %.1f%%, false-positive rate %.1f%%, avg net %.3f%%." % (
                 es.get("n"), es.get("precision", 0) * 100, es.get("fp_rate", 0) * 100, es.get("avg_net_pct", 0)),
             "- Any bar at random: precision %.1f%% (the signals have almost no edge over random entries)." % (
                 (res["all_bars"] or {}).get("precision", 0) * 100), "", "| signal | fired | precision | FP rate | avg net % |",
             "|---|---|---|---|---|"]
    for k, s in list(res["components"].items()) + [("flag:" + k, v) for k, v in res["shadow_flags"].items()]:
        if s:
            lines.append("| %s | %d | %.1f%% | %.1f%% | %.3f |" % (k, s["n"], s["precision"] * 100, s["fp_rate"] * 100, s["avg_net_pct"]))
    lines += ["", "Worst conditions for entry signals:", ""]
    for w in res["worst_conditions"]:
        lines.append("- %s: FP %.1f%% over %d signals (avg net %.3f%%)" % (w["condition"], w["fp_rate"] * 100, w["n"], w["avg_net_pct"]))
    lines.append(end)
    block = "\n".join(lines) + "\n"
    old = LESSONS.read_text() if LESSONS.exists() else "# Trading lessons\n\n"
    if start in old and end in old:
        old = old[:old.index(start)] + old[old.index(end) + len(end) + 1:]
    _atomic(LESSONS, old.rstrip() + "\n\n" + block)


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    cmd = argv[0] if argv else "all"
    os.environ["LIVE_TRADING"] = "false"
    os.environ["EXECUTE_ORDERS"] = "false"
    out = {}
    if cmd in ("audit", "all"):
        res = audit()
        write_audit(res)
        out["audit"] = {"entry_signals": res["entry_signals"], "worst": res["worst_conditions"][:3]}
    if cmd in ("run", "all"):
        out["research"] = run_research(use_ai="--no-ai" not in argv)
    if cmd in ("audit", "run", "all") and "--no-bus" not in argv:
        # Research <-> decision bus: publish findings, consume decision feedback.
        try:
            from . import research_bus
            ins = _read_json(INSIGHTS, {}) or {}
            board = _read_json(LEADERBOARD, {}).get("entries") or []
            out["bus"] = research_bus.cycle(out.get("research"), ins.get("signal_audit"), board)
        except Exception as e:  # the bus must never break the research night
            out["bus"] = {"error": type(e).__name__ + ": " + str(e)[:200]}
    print(json.dumps(out, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main())
