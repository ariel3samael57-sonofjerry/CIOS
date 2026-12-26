#!/usr/bin/env python3
"""Send the Recon-generated System Service Report via tg-notify.

Reads recon-output.txt, validates Telegram-safe plain text, splits into at
most two messages (<=3900 chars each, under tg-notify's 4000 cap) at the
Recon @@SPLIT@@ marker or a section boundary, sends with tg-notify, and
records delivery proof (exit code + tg-notify log tail) in state.
"""
import datetime
import hashlib
import json
import os
import subprocess
import sys
import time

BASE = "/root/cios/security/recon-report"
STATE = "/root/cios/state/system-report"
TG = "/root/cios/bin/tg-notify"
TG_LOG = "/root/cios/out/admin/tg-notify.log"
MAX = 3900
MODE = (sys.argv[1] if len(sys.argv) > 1 else "daily").strip().lower()
DRY = "--dry-run" in sys.argv

os.makedirs(STATE, exist_ok=True)
raw = open(f"{BASE}/recon-output.txt").read()
# Recon runtime may print findings/notes after report; keep report lines only
# by taking everything before a trailing FINDINGS dump if present.
lines = []
for line in raw.splitlines():
    if line.startswith("FINDINGS") or line.startswith("NOTES"):
        break
    lines.append(line.rstrip())
text = "\n".join(lines).strip() + "\n"

# Scrub guard: never send credential-shaped strings (tg-notify also redacts).
for bad in ("BEGIN OPENSSH", "BEGIN RSA", "BEGIN PRIVATE", "bot_token", "TELEGRAM_BOT_TOKEN"):
    if bad in text:
        print(json.dumps({"ok": False, "error": f"scrub guard tripped: {bad}"}))
        sys.exit(2)


def split_text(t):
    if len(t) <= MAX:
        return [t.replace("@@SPLIT@@\n", "").replace("@@SPLIT@@", "")]
    if "@@SPLIT@@" in t:
        a, b = t.split("@@SPLIT@@", 1)
        a = a.rstrip() + "\n\n(continued 1/2)\n"
        b = "CIOS SYSTEM SERVICE REPORT (continued 2/2)\n" + b.lstrip()
        if len(a) <= MAX and len(b) <= MAX:
            return [a, b]
        t = a + "\n" + b
    # Fallback: split at a section boundary nearest the middle.
    parts = []
    cur = t
    while len(cur) > MAX and len(parts) < 1:
        cut = cur.rfind("\n5) QUEUE", 0, MAX)
        if cut < 0:
            cut = cur.rfind("\n--------------------------------", 0, MAX)
        if cut < 0:
            cut = MAX - 40
        parts.append(cur[:cut].rstrip() + "\n\n(continued 1/2)\n")
        cur = "CIOS SYSTEM SERVICE REPORT (continued 2/2)\n" + cur[cut:].lstrip()
    parts.append(cur)
    return [p[:MAX] for p in parts[:2]]


messages = split_text(text)
stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%d-%H%M")
with open(f"{STATE}/report-{MODE}-{stamp}.txt", "w") as f:
    f.write(text)
with open(f"{STATE}/latest-{MODE}.txt", "w") as f:
    f.write(text)

proof = {"mode": MODE, "chars": len(text), "messages": [len(m) for m in messages],
         "dry_run": DRY, "sent": False, "results": []}
if DRY:
    print(json.dumps(proof))
    sys.exit(0)

log_before = 0
try:
    log_before = os.path.getsize(TG_LOG)
except Exception:
    pass

all_ok = True
for i, msg in enumerate(messages, 1):
    dedupe = "system-report-" + hashlib.sha256(
        f"{MODE}|{datetime.date.today().isoformat()}|{i}|{msg[:200]}".encode()).hexdigest()[:12]
    r = subprocess.run([TG, "--kind", "daily", "--dedupe", dedupe, msg],
                       capture_output=True, text=True, timeout=90)
    ok = r.returncode == 0
    all_ok = all_ok and ok
    proof["results"].append({"part": i, "rc": r.returncode, "dedupe": dedupe,
                              "stdout": (r.stdout or "")[-300:], "stderr": (r.stderr or "")[-300:]})
    if i < len(messages):
        time.sleep(2)

# tg-notify does not expose Telegram message_id; delivery proof is its
# exit code plus the appended log lines from this send.
try:
    with open(TG_LOG, "rb") as f:
        f.seek(log_before)
        proof["tg_log_tail"] = f.read().decode(errors="replace")[-1200:]
except Exception:
    proof["tg_log_tail"] = ""
proof["sent"] = all_ok
proof["message_id"] = None
proof["message_id_note"] = "tg-notify returns ok/log only; Telegram message_id not exposed by helper"
with open(f"{STATE}/delivery-{MODE}-{stamp}.json", "w") as f:
    json.dump(proof, f, indent=1)
with open(f"{STATE}/latest-delivery.json", "w") as f:
    json.dump(proof, f, indent=1)
print(json.dumps(proof))
sys.exit(0 if all_ok else 1)
