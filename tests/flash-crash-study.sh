#!/bin/sh
# Job #2434: offline check of research/studies/flash_crash_recovery.py.
set -eu
cd "$(dirname "$0")/.."
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
python3 - "$T" <<'PY'
import json, subprocess, sys
T = sys.argv[1]
# 20 flat bars at 100, crash to 90 over 2 bars, back to 95 at bar +3, 100 at bar +6
px = [100.0] * 20 + [96, 90, 92, 94, 95, 97, 99, 100.5] + [100.5] * 5
with open(f"{T}/X_15.csv", "w") as f:
    f.write("ts,open,high,low,close\n")
    for i, c in enumerate(px):
        f.write(f"{i * 900},{c},{max(c, px[i - 1] if i else c)},{c},{c}\n")
# second pair: crash that never recovers (censored)
with open(f"{T}/Y_15.csv", "w") as f:
    f.write("ts,open,high,low,close\n")
    for i, c in enumerate([50.0] * 20 + [40.0] * 10):
        f.write(f"{i * 900},{c},{c},{c},{c}\n")
out = subprocess.run([sys.executable, "research/studies/flash_crash_recovery.py",
                      "--drop", "0.06", f"{T}/X_15.csv", f"{T}/Y_15.csv"],
                     capture_output=True, text=True, check=True).stdout
r = json.loads(out)
ev = {e["pair"]: e for e in r["events"]}
x, y = ev["X_15"], ev["Y_15"]
assert abs(x["depth"] - 0.10) < 1e-9 and x["half_bars"] == 3 and x["full_bars"] == 6, x
assert y["censored"] and y["half_bars"] is None and abs(y["depth"] - 0.2) < 1e-9, y
s = r["summary"]
assert s["events"] == 2 and s["censored_full"] == 1
assert s["half_recovery_hours"]["median"] == 0.75 and s["full_recovery_hours"]["median"] == 1.5
print("flash crash study: ok")
PY
