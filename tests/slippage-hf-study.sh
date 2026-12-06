#!/bin/sh
# Job #2551: offline check of research/studies/slippage_hf.py.
set -eu
cd "$(dirname "$0")/.."
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
python3 - "$T" <<'PY'
import json, math, subprocess, sys
T = sys.argv[1]
with open(f"{T}/ticks.jsonl", "w") as f:
    for i in range(60):
        f.write(json.dumps({"pair": "AAA", "bid": 99.95, "ask": 100.05, "ts": i}) + "\n")
        f.write(json.dumps({"pair": "BBB", "bid": 1.0, "ask": 1.0, "ts": i}) + "\n")  # crossed/zero: skipped
    f.write("garbage\n")
# close alternates 100, 101 every 5-minute bar -> |log move| = log(1.01) per 5m step
with open(f"{T}/AAA_5.csv", "w") as f:
    f.write("ts,open,high,low,close\n")
    for i in range(200):
        c = 100.0 if i % 2 == 0 else 101.0
        f.write(f"{i * 300},{c},{c},{c},{c}\n")
out = subprocess.run([sys.executable, "research/studies/slippage_hf.py", "--ticks", f"{T}/ticks.jsonl",
                      "--ohlc", T, "--fee", "0.001"], capture_output=True, text=True, check=True).stdout
r = json.loads(out)
assert list(r) == ["AAA"], r
a = r["AAA"]
assert abs(a["spread_median"] - 0.001) < 1e-9
assert abs(a["round_trip_cost"] - 0.003) < 1e-9
m5 = a["holds"]["5m"]["mean_abs_move"]
assert abs(m5 - math.log(1.01)) < 1e-9
assert a["holds"]["15m"]["mean_abs_move"] == m5      # odd step: still one flip
assert "60m" not in a["holds"]                        # zero average move: no ratio
print("slippage hf study: ok")
PY
