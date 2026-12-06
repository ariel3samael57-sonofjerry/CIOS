#!/bin/sh
# Job #2580: offline check of the fitness weighting study on synthetic OHLC.
set -eu
cd "$(dirname "$0")/.."
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
python3 - "$tmp" <<'PY'
import csv, math, pathlib, random, sys
sys.path.insert(0, "research/studies")
import fitness_weighting as fw

d = pathlib.Path(sys.argv[1])
rng = random.Random(9)
for k in range(4):  # two mean-reverting, two trending synthetic pairs
    p, x, rows = 100.0, 0.0, []
    for t in range(900):
        if k < 2:
            x += -0.1 * x + rng.gauss(0, 0.006)
            p = 100 * math.exp(x)
        else:
            p *= math.exp(0.0008 + rng.gauss(0, 0.003))
        rows.append([t, p, p, p, p, p, 1, 1])
    with (d / f"SYN{k}USD_15.csv").open("w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["time", "open", "high", "low", "close", "vwap", "volume", "count"])
        w.writerows(rows)
(d / "SHORTUSD_15.csv").write_text("time,open,high,low,close\n1,1,1,1,1\n")

out = fw.run(d)
agg = out["aggregate"]
assert set(agg) == {str(x) for x in fw.LAMS}
assert all(v["pairs"] == 4 for v in agg.values()), "short file must be skipped"
for v in agg.values():
    assert 0 <= v["share_positive"] <= 1 and v["mean_test_dd"] >= 0
    assert -1 <= v["mean_rank_stability"] <= 1
# A heavier drawdown weight never picks a candidate with a larger train DD.
for pair in out["per_pair"].values():
    dds = [pair[lam]["train_dd"] for lam in fw.LAMS]
    assert all(a >= b - 1e-12 for a, b in zip(dds, dds[1:])), dds

# evaluate(): flat earns nothing; entry at bar 1 close, forced exit at the last bar, fee each side.
c = [100.0, 101.0, 102.0, 103.0]
assert fw.evaluate(c, [0, 0, 0, 0], 0, 4) == (0.0, 0.0, 0)
r, dd, n = fw.evaluate(c, [1, 1, 1, 1], 0, 4)
assert n == 1 and abs(dd - fw.FEE) < 1e-12 and abs(r - ((1 - fw.FEE) ** 2 * 103 / 101 - 1)) < 1e-12
assert abs(fw.spearman([1, 2, 3], [3, 2, 1]) + 1) < 1e-12
try:
    fw.run(d, interval="5")
except SystemExit:
    pass
else:
    raise AssertionError("missing interval must fail")
PY
echo "fitness weighting study: ok"
