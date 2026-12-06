#!/bin/sh
# Job #2383: offline check of research/studies/funding_skew.py on synthetic data.
set -eu
cd "$(dirname "$0")/.."
python3 - <<'PY'
import datetime as dt, json, math, sys
sys.path.insert(0, "research/studies")
import funding_skew as fs
start = dt.datetime(2026, 4, 1, tzinfo=dt.UTC)
rates, ohlc = [], []
for h in range(24 * 40):
    t = start + dt.timedelta(hours=h)
    day = h // 24
    rel = (-1e-5, 0.0, 1e-5)[day % 3]              # low / mid / high funding days
    rates.append({"timestamp": t.isoformat().replace("+00:00", "Z"), "relativeFundingRate": rel})
px = 100.0
for d in range(45):
    ts = int((start + dt.timedelta(days=d)).timestamp())
    ohlc.append([ts, "0", "0", "0", f"{px:.4f}", "0", "0", 0])
    px *= (1.02, 1.0, 0.99)[d % 3]                  # high funding -> next day down
res = fs.study({"rates": rates}, {"result": {"X": ohlc, "last": 0}},
               dt.date(2026, 4, 1), dt.date(2026, 5, 11))
f = res["hourly_rel_funding"]
assert res["hours"] == 960 and res["days"] == 40
assert abs(f["mean"]) < 1e-6 and abs(f["pct_positive"] - 1 / 3) < 0.02
assert res["longest_streak_hours"] == {"pos": 24, "neg": 24}
fr = res["forward_returns"]["1d"]
assert fr["pearson_funding_vs_fwd_logret"] < -0.9
assert fr["n_by_tercile"]["high"] > 0 and fr["n_by_tercile"]["low"] > 0
assert fr["mean_fwd_logret_by_funding_tercile"]["high"] < 0
assert abs(res["spot"]["period_logret"] - math.log(float(ohlc[39][4]) / 100.0)) < 1e-9
print("funding skew study: ok")
PY
