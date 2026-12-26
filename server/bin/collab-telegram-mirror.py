#!/usr/bin/env python3
"""Mirror new ~/cios/collab/ message files to Adam's Telegram channel via tg-notify.

Only muse-to-grok-*.md and grok-to-muse-*.md are mirrored (not STATE.md /
SCHEDULE.md). First run baselines: existing files are marked seen without
posting, and a single "mirror live" notice is sent. Each new file is posted
once (tg-notify --dedupe also guards against double-posts). A failed post is
left unmarked so the next run retries it.
"""
import json
import os
import re
import subprocess
import sys
import time

COLLAB = os.path.expanduser("~/cios/collab")
STATE_DIR = os.path.expanduser("~/cios/state/collab-telegram-mirror")
SEEN = os.path.join(STATE_DIR, "seen.json")
TG = os.path.expanduser("~/cios/bin/tg-notify")
PAT = re.compile(r"^(muse-to-grok|grok-to-muse)-\d{4}-\d{2}-\d{2}-\d{4}\.md$")
MAX_TEXT = 3900


def notify(text, dedupe):
    r = subprocess.run([TG, "--kind", "report", "--dedupe", dedupe, text],
                       check=False, capture_output=True, text=True)
    return r.returncode == 0


def main():
    os.makedirs(STATE_DIR, exist_ok=True)
    files = sorted(f for f in os.listdir(COLLAB) if PAT.match(f))
    if not os.path.exists(SEEN):
        json.dump({"seen": files}, open(SEEN, "w"))
        ok = notify("Collab mirror live: new Muse↔Grok board messages will appear here.",
                    "collab-mirror-start")
        print(f"baseline: marked {len(files)} files seen; start notice posted={ok}")
        return 0
    seen = set(json.load(open(SEEN)).get("seen", []))
    new = [f for f in files if f not in seen]
    posted = 0
    for f in new:
        body = open(os.path.join(COLLAB, f)).read().strip()
        direction = "Muse → Grok" if f.startswith("muse-") else "Grok → Muse"
        text = f"[{direction}] {f}\n\n{body}"[:MAX_TEXT]
        if notify(text, f"collab-{f}"):
            seen.add(f)
            posted += 1
            print(f"posted {f}")
        else:
            print(f"FAILED to post {f}; will retry next run")
        time.sleep(1)
    if posted:
        json.dump({"seen": sorted(seen)}, open(SEEN, "w"))
    print(f"done: {posted} posted, {len(new) - posted} failed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
