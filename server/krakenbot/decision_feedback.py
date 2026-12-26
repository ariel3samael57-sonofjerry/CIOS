"""Decision-engine side of the kraken bus (PAPER ONLY).

Reads the paper decision journal (bounded tail), joins each SIGNAL with its
PAPER_EXIT and publishes realized outcomes per signal component and regime
(decision.feedback), plus research requests for weak areas (decision.request).
Consumes research findings / web intel / macro features and writes advisory
hints to data/decision_hints.json. Web/macro features get weight 0 until they
are marked validated by replay/shadow. Hints never place orders, never change
the paper/live switch, PaperGuard or hard limits.

  python -m krakenbot.decision_feedback [--days 7] [--no-publish]
"""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

from . import bus

BOT = Path(os.environ.get("KRAKEN_DIR", Path(__file__).resolve().parent.parent))
JOURNAL = BOT / "data" / "journal.jsonl"
HINTS = BOT / "data" / "decision_hints.json"
TAIL_BYTES = 24 * 1024 * 1024
WEAK_MIN_N = 8
WEAK_WIN_RATE = 0.35


def read_tail(path, max_bytes=TAIL_BYTES):
    path = Path(path)
    if not path.exists():
        return []
    with path.open("rb") as fh:
        size = fh.seek(0, 2)
        fh.seek(max(0, size - max_bytes))
        data = fh.read()
    lines = data.split(b"\n")
    if size > max_bytes:
        lines = lines[1:]
    out = []
    for ln in lines:
        if b'"SIGNAL"' in ln or b'"PAPER_EXIT"' in ln:
            try:
                out.append(json.loads(ln))
            except Exception:
                pass
    return out


def outcomes(events, since):
    """Join SIGNAL -> next PAPER_EXIT on the same pair."""
    open_sig = {}
    sig_o, reg_o = {}, {}
    tot = {"trades": 0, "wins": 0, "pnl": 0.0, "fees": 0.0}
    for e in events:
        if e.get("ts", 0) < since:
            continue
        pair = e.get("pair")
        if e.get("event") == "SIGNAL":
            sh = e.get("shadow") or {}
            comps = list(e.get("reasons") or []) + [f"flag:{k}" for k, v in (sh.get("flags") or {}).items() if v]
            fg = (sh.get("fear_greed") or {}).get("classification") or "unknown"
            open_sig[pair] = {"comps": comps, "regime": f"fng:{fg}"[:40]}
        elif e.get("event") == "PAPER_EXIT" and pair in open_sig:
            s = open_sig.pop(pair)
            pnl = float(e.get("pnl") or 0.0)
            win = pnl > 0
            tot["trades"] += 1; tot["wins"] += win; tot["pnl"] += pnl; tot["fees"] += float(e.get("fee") or 0.0)
            for k in s["comps"][:20]:
                o = sig_o.setdefault(str(k)[:40], {"n": 0, "wins": 0, "pnl": 0.0})
                o["n"] += 1; o["wins"] += win; o["pnl"] += pnl
            o = reg_o.setdefault(s["regime"], {"n": 0, "wins": 0, "pnl": 0.0})
            o["n"] += 1; o["wins"] += win; o["pnl"] += pnl
    for d in (sig_o, reg_o):
        for o in d.values():
            o["pnl"] = round(o["pnl"], 4)
    tot["pnl"], tot["fees"] = round(tot["pnl"], 4), round(tot["fees"], 4)
    return sig_o, reg_o, tot


def weak_areas(sig_o, reg_o):
    reqs = []
    for prefix, d in (("signal", sig_o), ("regime", reg_o)):
        for k, o in d.items():
            if o["n"] >= WEAK_MIN_N:
                wr = o["wins"] / o["n"]
                if wr < WEAK_WIN_RATE or o["pnl"] < 0:
                    pr = round(min(1.0, (WEAK_WIN_RATE - min(wr, WEAK_WIN_RATE)) * 2 + min(0.5, o["n"] / 200)), 3)
                    reqs.append({"area": f"{prefix}:{k}"[:80],
                                 "reason": f"realized win rate {wr:.0%} over {o['n']} paper trades, pnl {o['pnl']:.2f}",
                                 "priority": pr})
    return sorted(reqs, key=lambda r: -r["priority"])[:5]


def build_hints(msgs, prev=None):
    hints = dict(prev or {})
    hints.setdefault("signal_weights", {})
    hints.setdefault("features", {})
    for m in msgs:
        p = m["payload"]
        if m["topic"] == "research.findings":
            w = {}
            for k, s in p["signal_stats"].items():
                if s.get("n", 0) >= 30:
                    w[k] = round(max(0.25, min(1.5, s["precision"] / 0.5)), 3)  # 50% precision = neutral
            hints["signal_weights"] = w
            hints["research_confidence"] = p["confidence"]
            hints["findings_ts"] = m["ts"]
        elif m["topic"] in ("research.webintel", "research.macro"):
            name = m["topic"].split(".")[1]
            hints["features"][name] = {"ts": m["ts"], "validated": bool(p.get("validated")),
                                       "weight": 0.0 if not p.get("validated") else 0.1,
                                       "summary": (p.get("regime") or p.get("market") or {})}
    hints["advisory_only"] = True
    hints["updated"] = time.time()
    return hints


def cycle(days=7, publish=True, root=None, journal=None, hints_path=None):
    since = time.time() - days * 86400
    sig_o, reg_o, tot = outcomes(read_tail(journal or JOURNAL), since)
    out = {"trades": tot["trades"]}
    if publish:
        out["feedback_id"] = bus.publish("decision.feedback", "decision",
                                         {"window_s": days * 86400, "signal_outcomes": sig_o,
                                          "regime_outcomes": reg_o, "totals": tot}, root=root)
        out["requests"] = [bus.publish("decision.request", "decision", r, root=root) for r in weak_areas(sig_o, reg_o)]
    msgs = bus.consume("decision", root=root)
    hp = Path(hints_path or HINTS)
    try:
        prev = json.loads(hp.read_text())
    except Exception:
        prev = None
    hints = build_hints(msgs, prev)
    hp.parent.mkdir(parents=True, exist_ok=True)
    tmp = hp.with_suffix(".tmp")
    tmp.write_text(json.dumps(hints, indent=1, default=str))
    tmp.replace(hp)
    out["consumed"] = len(msgs)
    return out


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    os.environ["LIVE_TRADING"] = "false"
    os.environ["EXECUTE_ORDERS"] = "false"
    days = int(argv[argv.index("--days") + 1]) if "--days" in argv else 7
    print(json.dumps(cycle(days=days, publish="--no-publish" not in argv)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
