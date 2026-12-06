#!/bin/sh
# Job #2412: offline check of research/studies/funding_vs_paper_trades.py.
set -eu
cd "$(dirname "$0")/.."
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
python3 - "$T" <<'PY'
import datetime as dt, json, subprocess, sys
T = sys.argv[1]
start = dt.datetime(2026, 11, 1, tzinfo=dt.UTC)
rates = [{"timestamp": (start + dt.timedelta(hours=h)).isoformat().replace("+00:00", "Z"),
          "relativeFundingRate": (h % 3) * 1e-5} for h in range(300)]
json.dump({"rates": rates}, open(f"{T}/f.json", "w"))
with open(f"{T}/j.jsonl", "w") as j:
    for i in range(30):
        ts = (start + dt.timedelta(hours=i * 3 + i % 3)).timestamp()
        win = (i % 3) == 2                  # only high-funding entries win
        j.write(json.dumps({"ts": ts, "event": "PAPER_POSITION", "pair": "XBT", "entry": 100.0, "qty": 1.0}) + "\n")
        j.write("not json\n")
        j.write(json.dumps({"ts": ts + 60, "event": "PAPER_EXIT", "pair": "XBT", "pnl": 1.0 if win else -1.0}) + "\n")
out = subprocess.run([sys.executable, "research/studies/funding_vs_paper_trades.py",
                      f"{T}/j.jsonl", f"{T}/f.json"], capture_output=True, text=True, check=True).stdout
r = json.loads(out)
assert r["matched_trades"] == 30, r
b = r["by_funding_tercile"]
assert b["high"]["win_rate"] == 1.0 and b["low"]["win_rate"] == 0.0, b
assert abs(b["high"]["mean_ret"] - 0.01) < 1e-12
assert abs(r["pearson_funding_vs_trade_ret"] - 0.8660254) < 1e-6  # x in {0,1,2} vs y in {-1,-1,+1}
# Directory mode: rotated journal-*.jsonl first, then live journal.jsonl.
# Split mid-trade so one position opens in the rotated file and closes in
# the live one; an unrelated file must be ignored.
import os
lines = open(f"{T}/j.jsonl").read().splitlines(keepends=True)
os.makedirs(f"{T}/data")
open(f"{T}/data/journal-20261101T000000Z.jsonl", "w").writelines(lines[:46])
open(f"{T}/data/journal.jsonl", "w").writelines(lines[46:])
open(f"{T}/data/stock_journal.jsonl", "w").writelines(lines[:3])
out2 = subprocess.run([sys.executable, "research/studies/funding_vs_paper_trades.py",
                       f"{T}/data", f"{T}/f.json"], capture_output=True, text=True, check=True).stdout
assert json.loads(out2) == r, "directory mode must match single-file result"
empty = subprocess.run([sys.executable, "research/studies/funding_vs_paper_trades.py",
                        T + "/nothing_here", f"{T}/f.json"], capture_output=True, text=True)
assert empty.returncode != 0
print("funding vs paper trades study: ok")
PY
