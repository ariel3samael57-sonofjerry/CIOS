#!/usr/bin/env python3
"""Forex advisory shadow (paper-only, executed=false always).

Reads new scalp signals, computes deterministic sizing, asks local Mellum
(127.0.0.1:18080) for take/skip + risk advisory when /tmp/llm.lock is free
(harvest holds it for its whole run; we never contend). Model numbers are
validated against deterministic arithmetic and rejected if inconsistent.
Fail-open: deterministic advisory is logged immediately; model enrichment
is appended later when the lock frees. NO orders, NO guard/strategy changes.
"""
import fcntl, json, os, re, sys, time, urllib.request
from datetime import datetime, timezone
from pathlib import Path

BASE = Path("/root/cios/forexbot")
SIGNALS = BASE / "state/scalp-signals.jsonl"
OUT = BASE / "state/advisory-shadow.jsonl"
STATE = BASE / "state/advisory-shadow-state.json"
CONFIG = BASE / "state/scalp-config.json"
PAPER = BASE / "state/scalp-paper-state.json"
LOCK = "/tmp/llm.lock"
ENDPOINT = "http://127.0.0.1:18080/v1/chat/completions"
MODEL_TIMEOUT = 120
POLL = 20

def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

def load_json(p, default):
    try:
        return json.loads(Path(p).read_text())
    except Exception:
        return default

def pip_size(pair):
    return 0.01 if pair.endswith("_JPY") else 0.0001

def deterministic(sig, cfg, equity):
    risk_cap = float(cfg.get("risk_pct", 0.2))
    risk_usd = equity * risk_cap / 100.0
    stop = float(sig["stop_dist"]); ref = float(sig["ref_price"]); pair = sig["pair"]
    # USD pnl per unit for a stop-distance move
    if pair.endswith("_USD"):
        per_unit = stop
    elif pair.startswith("USD_"):
        per_unit = stop / ref
    else:
        per_unit = stop
    units = int(risk_usd / per_unit) if per_unit > 0 else 0
    units = min(units, int(cfg.get("max_units", 250000)))
    return {
        "risk_cap_pct": risk_cap, "equity_usd": round(equity, 2),
        "risk_usd_at_cap": round(risk_usd, 2), "units_at_cap": units,
        "stop_pips": round(stop / pip_size(pair), 2),
        "target_pips": round(float(sig["target_dist"]) / pip_size(pair), 2),
        "rr": round(float(sig["target_dist"]) / stop, 3) if stop else None,
        "spread_frac_of_stop": round(float(sig.get("spread_pips", 0)) * pip_size(pair) / stop, 4) if stop else None,
    }

def units_for_risk(det, cfg, risk_pct):
    if det["risk_cap_pct"] <= 0:
        return 0
    u = int(det["units_at_cap"] * risk_pct / det["risk_cap_pct"])
    return min(u, int(cfg.get("max_units", 250000)))

def validate_model(raw, det, cfg):
    """Return (ok, parsed_or_reason). Reject inconsistent arithmetic."""
    m = re.search(r"\{.*\}", raw or "", re.S)
    if not m:
        return False, "no_json"
    try:
        p = json.loads(m.group(0))
    except Exception:
        return False, "bad_json"
    action = str(p.get("action", "")).lower()
    if action not in ("take", "skip"):
        return False, "bad_action"
    try:
        risk = float(p["risk_pct"]); units = int(p["units"])
    except Exception:
        return False, "bad_numbers"
    if not (0 < risk <= det["risk_cap_pct"] + 1e-9):
        return False, f"risk_over_cap:{risk}>{det['risk_cap_pct']}"
    expected = units_for_risk(det, cfg, risk)
    if expected <= 0 or abs(units - expected) > max(2, 0.25 * expected):
        return False, f"units_inconsistent:{units}vs{expected}"
    rationale = str(p.get("rationale", ""))[:300]
    return True, {"action": action, "risk_pct": risk, "units": units,
                  "expected_units": expected, "rationale": rationale}

def ask_model(sig, det):
    prompt = (
        f"Forex scalp signal {sig['pair']} direction {sig['direction']} setup {sig.get('setup')} "
        f"ref {sig['ref_price']} stop_pips {det['stop_pips']} target_pips {det['target_pips']} "
        f"rr {det['rr']} spread_pips {sig.get('spread_pips')} equity_usd {det['equity_usd']} "
        f"risk_cap_pct {det['risk_cap_pct']} deterministic_units_at_cap {det['units_at_cap']}. "
        f"Advisory only, no execution. Reply JSON only: "
        f'{{"action":"take" or "skip","risk_pct":number<={det["risk_cap_pct"]},'
        f'"units":integer consistent with risk_pct,"rationale":"short"}}'
    )
    body = json.dumps({"model": "mellum", "temperature": 0, "max_tokens": 220,
                       "messages": [{"role": "system", "content": "Reply with JSON only. Be brief."},
                                    {"role": "user", "content": prompt}]}).encode()
    req = urllib.request.Request(ENDPOINT, data=body, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=MODEL_TIMEOUT) as r:
        data = json.loads(r.read())
    return data["choices"][0]["message"]["content"]

def append(rec):
    with open(OUT, "a") as f:
        f.write(json.dumps(rec) + "\n")

def key(sig):
    return f"{sig.get('pair')}|{sig.get('signal_time')}|{sig.get('decision')}"

def process(sig, replay=False):
    cfg = load_json(CONFIG, {})
    equity = float(load_json(PAPER, {}).get("cash", cfg.get("sleeve_start_cash", 10000)))
    det = deterministic(sig, cfg, equity)
    rec = {"type": "advisory", "at": now(), "executed": False, "mode": "advisory_shadow",
           "replay": replay, "signal_key": key(sig), "pair": sig["pair"],
           "signal_time": sig.get("signal_time"), "direction": sig.get("direction"),
           "setup": sig.get("setup"), "paper_decision": sig.get("decision"),
           "paper_reason": sig.get("reason"), "deterministic": det,
           "advisory": {"action": "take", "risk_pct": det["risk_cap_pct"],
                        "units": det["units_at_cap"], "source": "deterministic"},
           "model_status": "pending_lock"}
    append(rec)
    return rec

def try_enrich(pending):
    """One non-blocking lock attempt; enrich all pending if acquired."""
    if not pending:
        return pending
    lockf = open(LOCK, "w")
    try:
        fcntl.flock(lockf, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        lockf.close()
        return pending
    cfg = load_json(CONFIG, {})
    remaining = []
    try:
        for item in pending:
            sig, det = item["signal"], item["deterministic"]
            try:
                raw = ask_model(sig, det)
            except Exception as e:
                append({"type": "enrichment", "at": now(), "executed": False,
                        "signal_key": item["signal_key"], "model_status": f"error:{type(e).__name__}"})
                continue
            ok, parsed = validate_model(raw, det, cfg)
            if ok:
                append({"type": "enrichment", "at": now(), "executed": False,
                        "signal_key": item["signal_key"], "model_status": "ok",
                        "advisory": {**parsed, "source": "mellum_validated"}})
            else:
                append({"type": "enrichment", "at": now(), "executed": False,
                        "signal_key": item["signal_key"], "model_status": f"rejected:{parsed}",
                        "raw_truncated": (raw or "")[:300]})
    finally:
        fcntl.flock(lockf, fcntl.LOCK_UN)
        lockf.close()
    return remaining

def main():
    if "--replay-last" in sys.argv:
        lines = [l for l in SIGNALS.read_text().splitlines() if l.strip()]
        sig = json.loads(lines[-1])
        rec = process(sig, replay=True)
        state = load_json(STATE, {"offset": SIGNALS.stat().st_size if SIGNALS.exists() else 0, "pending": []})
        state.setdefault("pending", []).append(
            {"signal_key": rec["signal_key"], "signal": sig, "deterministic": rec["deterministic"]})
        STATE.write_text(json.dumps(state))
        print(json.dumps(rec))
        return
    state = load_json(STATE, None)
    if state is None:  # first start: no backfill of historical signals
        state = {"offset": SIGNALS.stat().st_size if SIGNALS.exists() else 0, "pending": []}
        STATE.write_text(json.dumps(state))
    while True:
        try:
            size = SIGNALS.stat().st_size if SIGNALS.exists() else 0
            if size < state["offset"]:
                state["offset"] = 0
            if size > state["offset"]:
                with open(SIGNALS) as f:
                    f.seek(state["offset"])
                    chunk = f.read()
                    state["offset"] = f.tell()
                for line in chunk.splitlines():
                    if not line.strip():
                        continue
                    try:
                        sig = json.loads(line)
                    except Exception:
                        continue
                    rec = process(sig)
                    state["pending"].append({"signal_key": rec["signal_key"], "signal": sig,
                                              "deterministic": rec["deterministic"]})
            state["pending"] = try_enrich(state.get("pending", []))
            STATE.write_text(json.dumps(state))
        except Exception as e:
            print(f"advisory-shadow fail-open: {type(e).__name__}: {e}", flush=True)
        time.sleep(POLL)

if __name__ == "__main__":
    main()
