#!/usr/bin/env python3
"""SEAL SIEGE Nation-State Threat Defense — alert plumbing.

Reads the Seal matcher's matches.jsonl, appends NEW matches (score>=50 or
nation-attributed) to nation-alerts.jsonl, and sends Telegram via tg-notify
for new high-confidence or nation-attributed matches. Dedupe by subject+kind
in a state file. Reasoning lives in Seal; this is notification plumbing only
(same split as DAFNA: Recon reasons, report.py notifies).
"""
import json, os, subprocess, sys

STATE = "/root/cios/state/nation-threat"
MATCHES = os.path.join(STATE, "matches.jsonl")
ALERTS = os.path.join(STATE, "nation-alerts.jsonl")
SEEN = os.path.join(STATE, "alert-seen.json")
TG = "/root/cios/bin/tg-notify"

def main():
    seen = set()
    try:
        seen = set(json.load(open(SEEN)))
    except Exception:
        pass
    new_alerts = []
    try:
        lines = open(MATCHES).read().splitlines()
    except Exception:
        print("no matches file")
        return 0
    for line in lines:
        line = line.strip()
        if not line:
            continue
        try:
            m = json.loads(line)
        except Exception:
            continue
        if m.get("kind") == "technique":
            continue
        key = f"{m.get('subject')}|{m.get('kind')}|{m.get('ioc_source','')}"
        if key in seen:
            continue
        seen.add(key)
        if m.get("score", 0) >= 50 or m.get("attribution") == "nation-candidate":
            new_alerts.append(m)
    if new_alerts:
        with open(ALERTS, "a") as f:
            for m in new_alerts:
                f.write(json.dumps(m) + "\n")
        urgent = [m for m in new_alerts if m.get("confidence") == "high" or m.get("attribution") == "nation-candidate"]
        if urgent:
            lines_out = ["[OTAN] Nation-state threat matcher: new high-confidence match(es)"]
            for m in urgent[:8]:
                groups = ",".join(m.get("group_candidates") or []) or "none"
                lines_out.append(
                    f"- {m.get('subject')} kind={m.get('kind')} score={m.get('score')} "
                    f"attribution={m.get('attribution')} groups={groups} ladder={m.get('ladder')}")
            lines_out.append("Proposals only; guarded apply path. See /root/cios/state/nation-threat/")
            try:
                subprocess.run([TG, "\n".join(lines_out)], timeout=60,
                               capture_output=True, text=True)
            except Exception as e:
                print(f"tg-notify failed (quiet): {e}", file=sys.stderr)
    json.dump(sorted(seen), open(SEEN, "w"))
    print(f"nation_alert: {len(new_alerts)} new alerts appended")
    return 0

if __name__ == "__main__":
    sys.exit(main())
