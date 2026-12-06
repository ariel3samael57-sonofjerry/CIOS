#!/bin/sh
# Job #2401: offline check of research/studies/weekend_vol.py on synthetic data.
set -eu
cd "$(dirname "$0")/.."
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
python3 - "$T" <<'PY'
import datetime as dt, json, math, random, subprocess, sys
T = sys.argv[1]
rng = random.Random(2401)
d0 = dt.date(2025, 1, 6)                     # a Monday
rows, px, big_next, week_big = [], 100.0, False, False
for i in range(7 * 60):
    d = d0 + dt.timedelta(days=i)
    wd = d.weekday()
    if wd == 0:
        week_big = big_next                   # vol regime set by last weekend
    sigma = (0.002 if wd >= 5 else (0.03 if week_big else 0.01))
    r = rng.gauss(0, sigma)
    if wd == 6:                               # Sunday: every 3rd weekend jumps 8 %
        big_next = (i // 7) % 3 == 0
        r += 0.08 if big_next else 0.0
    px *= math.exp(r)
    ts = int(dt.datetime(d.year, d.month, d.day, tzinfo=dt.UTC).timestamp())
    rows.append(f"{ts},{px},{px * 1.001},{px * 0.999},{px}")
open(f"{T}/s.csv", "w").write("ts,open,high,low,close\n" + "\n".join(rows) + "\n")
out = subprocess.run([sys.executable, "research/studies/weekend_vol.py", f"S={T}/s.csv"],
                     capture_output=True, text=True, check=True).stdout
r = json.loads(out)["S"]
assert r["weeks"] >= 55, r
assert r["big_weekend_threshold_abs_move"] > 0.05, r  # the 8 % jump weekends
assert r["corr_absweekend_nextvol"] > 0.6, r["corr_absweekend_nextvol"]
assert r["next_vol_after_big_weekends"] > 2 * r["next_vol_after_small_weekends"]
print("weekend vol study: ok")
PY
