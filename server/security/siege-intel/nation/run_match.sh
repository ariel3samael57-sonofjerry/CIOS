#!/bin/bash
# SEAL SIEGE Nation-State Threat Defense — hourly IOC/TTP matching.
# gatherer refresh (public sources cached) -> 4 Seal match chunks ->
# Seal reducer -> alert plumbing.
set -euo pipefail
cd /root/cios/security/siege-intel/nation
mkdir -p /root/cios/state/nation-threat
exec >> /root/cios/state/nation-threat/match.log 2>&1
echo "=== nation match $(date -u +%FT%TZ) ==="
python3 gather_nation.py > /dev/null
# Pre-split telemetry so each Seal chunk reads only its own rows.
# Scanning all rows in every chunk exceeded Seal 1M instruction limit
# as telemetry grew (OTAN hourly failures Dec 21-22).
# Adaptive chunking (2026-12-26, job #17084): fixed-16 failed as
# telemetry grew to ~35.6k rows (2,225/chunk hit Seal instruction
# limit). Derive chunk count from row count, target <=1000 rows/chunk
# (headroom for IOC-load fixed overhead), floor 16. Count is passed
# to nation_match.seal / nation_reduce.seal via nchunks.txt.
NCHUNKS=$(python3 - <<'PYEOF'
import math, pathlib
src=pathlib.Path("telemetry_ips.tsv").read_text().splitlines()
header, rows = src[0], [r for r in src[1:] if r.strip()]
target=1000
nchunks=max(16, math.ceil(len(rows)/target))
out=pathlib.Path("/root/cios/state/nation-threat"); out.mkdir(parents=True, exist_ok=True)
for k in range(nchunks):
    chunk=[r for i,r in enumerate(rows) if i % nchunks == k]
    (out/f"telemetry-chunk-{k}.tsv").write_text(header+"\n"+"\n".join(chunk)+"\n")
(out/"nchunks.txt").write_text(str(nchunks)+"\n")
print(nchunks)
PYEOF
)
echo "pre-split telemetry into $NCHUNKS adaptive chunks (target <=1000 rows/chunk)"
python3 /root/cios/repo/contrib/seal/sealc.py check nation_match.seal
python3 /root/cios/repo/contrib/seal/sealc.py check nation_reduce.seal
for K in $(seq 0 $((NCHUNKS-1))); do
  echo "$K" > /root/cios/state/nation-threat/chunk.txt
  python3 /root/cios/repo/contrib/seal/sealc.py run nation_match.seal
done
python3 /root/cios/repo/contrib/seal/sealc.py run nation_reduce.seal
python3 nation_alert.py
echo "=== nation match complete $(date -u +%FT%TZ) ==="
