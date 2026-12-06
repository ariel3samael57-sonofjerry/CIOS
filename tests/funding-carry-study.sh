#!/bin/sh
# Job #2572: offline check of research/studies/funding_carry.py.
set -eu
cd "$(dirname "$0")/.."
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
python3 - "$T" <<'PY'
import datetime as dt, json, subprocess, sys
T = sys.argv[1]
start = dt.datetime(2026, 7, 1, tzinfo=dt.UTC)
rates = [{"timestamp": (start + dt.timedelta(hours=h)).isoformat(),
          "relativeFundingRate": 1e-5 if h < 48 else -1e-5} for h in range(96)]
rates.append({"timestamp": "2026-06-30T23:00:00+00:00", "relativeFundingRate": 1.0})  # out of range
json.dump({"rates": rates}, open(f"{T}/f.json", "w"))
with open(f"{T}/j.jsonl", "w") as j:
    for i, hrs in enumerate((1, 2, 3, 4, 10)):
        t0 = 1_800_000_000 + i * 100_000
        j.write(json.dumps({"ts": t0, "event": "PAPER_POSITION", "pair": f"P{i}"}) + "\n")
        j.write(json.dumps({"ts": t0 + hrs * 3600, "event": "PAPER_EXIT", "pair": f"P{i}"}) + "\n")
out = subprocess.run([sys.executable, "research/studies/funding_carry.py", f"{T}/f.json",
                      "--start", "2026-07-01", "--end", "2026-07-05", "--journal", f"{T}/j.jsonl",
                      "--fee-rt", "0.001"], capture_output=True, text=True, check=True).stdout
r = json.loads(out)
assert r["hours"] == 96 and abs(r["quarter_carry_long"]) < 1e-12
assert abs(r["worst_24h_carry_long"] - 24e-5) < 1e-12 and abs(r["best_24h_carry_long"] + 24e-5) < 1e-12
assert r["paper_hold_hours"]["n"] == 5 and r["paper_hold_hours"]["median"] == 3
assert abs(r["pct_hours_long_pays"] - 0.5) < 1e-12
print("funding carry study: ok")
PY
