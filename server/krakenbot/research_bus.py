"""Research-engine side of the kraken bus (PAPER ONLY).

publish_findings(): signal precision / FP rates, regime stats, ranked candidate
params and a confidence figure from the nightly research + audit.
consume_feedback(): decision feedback (realized outcomes per signal/regime) and
research requests; requests are stored for the next research night and for the
self-dev proposal step. Nothing here can place orders.
"""
from __future__ import annotations

import json
import os
import time
from pathlib import Path

from . import bus

STATE = Path(os.environ.get("CIOS_STATE", Path.home() / "cios" / "state"))
REQUESTS = STATE / "krakenbot-research-requests.json"


def _read(path, default):
    try:
        return json.loads(Path(path).read_text())
    except Exception:
        return default


def build_findings(summary=None, audit=None, board=None):
    audit = audit or {}
    sig = {}
    for group in ("components", "shadow_flags"):
        for k, s in (audit.get(group) or {}).items():
            if s:
                sig[k] = {"n": int(s["n"]), "precision": float(s["precision"]), "fp_rate": float(s["fp_rate"]),
                          "avg_net_pct": float(s.get("avg_net_pct", 0.0))}
    reg = {}
    for name, buckets in (audit.get("conditions") or {}).items():
        for b in buckets[:8]:
            reg[f"{name} {b['bucket']}"[:80]] = {"n": int(b["n"]), "win_rate": float(b["precision"]),
                                                 "pnl": float(b.get("avg_net_pct", 0.0))}
            if len(reg) >= 60:
                break
    cands = []
    for e in (board or [])[:5]:
        item = {"id": str(e.get("id", ""))[:40], "score": float(e.get("score") or 0.0),
                "trades": int(e.get("trades") or 0), "win_rate": float(e.get("win_rate") or 0.0)}
        if isinstance(e.get("signal_filter"), dict) and isinstance(e.get("policy"), dict):
            item["params"] = {"signal_filter": e["signal_filter"], "policy": e["policy"]}
        cands.append(item)
    es = audit.get("entry_signals") or {}
    n = int(es.get("n") or 0)
    conf = round(min(1.0, n / 500.0), 3)  # more labelled signals -> more trust
    out = {"signal_stats": sig, "regime_stats": reg, "candidates": cands, "confidence": conf,
           "entry_precision": float(es.get("precision") or 0.0)}
    if summary and isinstance(summary, dict):
        out["research"] = {k: summary.get(k) for k in ("candidates", "passed_validation", "promoted")
                           if isinstance(summary.get(k), (int, float, str)) or summary.get(k) is None}
    return out


def publish_findings(summary=None, audit=None, board=None, root=None):
    payload = build_findings(summary, audit, board)
    try:
        return bus.publish("research.findings", "research", payload, root=root)
    except bus.BusError:
        payload["candidates"] = [{k: v for k, v in c.items() if k != "params"} for c in payload["candidates"]]
        return bus.publish("research.findings", "research", payload, root=root)


def consume_feedback(root=None, path=None):
    path = Path(path or REQUESTS)
    msgs = bus.consume("research", root=root)
    data = _read(path, {"requests": [], "feedback": None})
    for m in msgs:
        p = m["payload"]
        if m["topic"] == "decision.request":
            data["requests"].append({"area": p["area"][:80], "reason": p["reason"][:200],
                                     "priority": max(0.0, min(1.0, float(p["priority"]))), "ts": m["ts"]})
        elif m["topic"] == "decision.feedback":
            data["feedback"] = {"ts": m["ts"], "totals": p["totals"], "signal_outcomes": p["signal_outcomes"],
                                "regime_outcomes": p["regime_outcomes"]}
    # keep newest request per area, at most 20, drop older than 14 days
    cutoff = time.time() - 14 * 86400
    best = {}
    for r in data["requests"]:
        if r["ts"] >= cutoff and (r["area"] not in best or r["ts"] > best[r["area"]]["ts"]):
            best[r["area"]] = r
    data["requests"] = sorted(best.values(), key=lambda r: -r["priority"])[:20]
    data["updated"] = time.time()
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, indent=1))
    tmp.replace(path)
    return {"consumed": len(msgs), "open_requests": len(data["requests"])}


def cycle(summary=None, audit=None, board=None, root=None, journal=None, hints_path=None):
    """Publish findings, then run the decision consumer so hints stay current
    even when nightly self-dev is skipped. Consume decision feedback last so
    the same cycle can pick up freshly published outcomes.
    """
    mid = publish_findings(summary, audit, board, root=root)
    decision = None
    try:
        from . import decision_feedback as df
        decision = df.cycle(publish=True, root=root, journal=journal, hints_path=hints_path)
    except Exception as e:  # decision side must never break the research night
        decision = {"error": type(e).__name__ + ": " + str(e)[:200]}
    fb = consume_feedback(root=root)
    return {"published": mid, **fb, "decision": decision}
