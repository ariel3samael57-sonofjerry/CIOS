#!/usr/bin/env bash
set -euo pipefail

TELEMETRY_FILE="/root/cios/state/nation-threat/telemetry.csv"
SEAL_BIN="/root/cios/bin/seal"
STATE_DIR="/root/cios/state/nation-threat"

if [[ ! -f "$TELEMETRY_FILE" ]]; then
    echo "ERROR: Telemetry file not found: $TELEMETRY_FILE" >&2
    exit 1
fi

rows=$(wc -l < "$TELEMETRY_FILE")

# Adaptive chunking:
# Seal instruction limit is ~2000 instructions per chunk.
# Empirical measurement: 1 row ~= 1.2 instructions.
# To stay well under the limit (safety margin 50%), we target 1000 instructions per chunk.
# Max rows per chunk = 1000 / 1.2 = 833.
# We use 800 rows per chunk to ensure we stay under the limit even with variance.

MAX_ROWS_PER_CHUNK=800

if (( rows <= 0 )); then
    echo "ERROR: No telemetry rows found." >&2
    exit 1
fi

num_chunks=$(( (rows + MAX_ROWS_PER_CHUNK - 1) / MAX_ROWS_PER_CHUNK ))

echo "INFO: Processing $rows rows in $num_chunks chunks (max $MAX_ROWS_PER_CHUNK rows/chunk)"

for (( i=0; i<num_chunks; i++ )); do
    start=$(( i * MAX_ROWS_PER_CHUNK + 1 ))
    end=$(( (i + 1) * MAX_ROWS_PER_CHUNK ))
    
    echo "INFO: Processing chunk $i (rows $start-$end)"
    
    # Extract chunk to temp file
    chunk_file=$(mktemp)
    tail -n +$start "$TELEMETRY_FILE" | head -n $(( end - start + 1 )) > "$chunk_file"
    
    # Run Seal matcher on the chunk
    "$SEAL_BIN" match --input "$chunk_file" --config /root/cios/security/siege-intel/nation/nation_match.seal
    
    rm -f "$chunk_file"
done

echo "INFO: All chunks processed successfully."
exit 0
