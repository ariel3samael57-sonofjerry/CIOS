#!/usr/bin/env bash
set -euo pipefail

# CIOS SEC-OTAN22: Adaptive chunking for nation threat telemetry matching
# Enforces instruction headroom: seals fail if single chunk exceeds safe rows (~1800)
SAFE_CHUNK_ROWS=1500
MIN_CHUNKS=16
TELEMETRY_FILE="${1:-/root/cios/state/nation-threat/telemetry.csv}"
OUT_DIR="${2:-/root/cios/state/nation-threat/chunks}"

if [ ! -f "$TELEMETRY_FILE" ]; then
    echo "Telemetry file not found: $TELEMETRY_FILE" >&2
    exit 1
fi

TOTAL_ROWS=$(wc -l < "$TELEMETRY_FILE" | tr -d ' ')
if [ "$TOTAL_ROWS" -le 0 ]; then
    TOTAL_ROWS=1
fi

# Compute adaptive chunk count ensuring each chunk <= SAFE_CHUNK_ROWS
ADAPTIVE_CHUNKS=$(( (TOTAL_ROWS + SAFE_CHUNK_ROWS - 1) / SAFE_CHUNK_ROWS ))
if [ "$ADAPTIVE_CHUNKS" -lt "$MIN_CHUNKS" ]; then
    CHUNKS="$MIN_CHUNKS"
else
    CHUNKS="$ADAPTIVE_CHUNKS"
fi

ROWS_PER_CHUNK=$(( (TOTAL_ROWS + CHUNKS - 1) / CHUNKS ))
echo "Telemetry rows=${TOTAL_ROWS}, adaptive chunks=${CHUNKS} (target <= ${SAFE_CHUNK_ROWS}/chunk, actual ~${ROWS_PER_CHUNK})"

mkdir -p "$OUT_DIR"
rm -f "$OUT_DIR"/chunk_*.csv "$OUT_DIR"/result_*.log

split -l "$ROWS_PER_CHUNK" -d -a 4 "$TELEMETRY_FILE" "$OUT_DIR/chunk_"

FAILED=0
CHUNK_IDX=0
for CHUNK in "$OUT_DIR"/chunk_*; do
    [ -f "$CHUNK" ] || continue
    if ! sealc exec nation_match.seal --input "$CHUNK" --chunk-id "$CHUNK_IDX" > "$OUT_DIR/result_${CHUNK_IDX}.log" 2>&1; then
        echo "sealc error: chunk $CHUNK_IDX failed runtime execution" >&2
        FAILED=1
        break
    fi
    CHUNK_IDX=$((CHUNK_IDX + 1))
done

if [ "$FAILED" -ne 0 ]; then
    exit 1
fi
exit 0
