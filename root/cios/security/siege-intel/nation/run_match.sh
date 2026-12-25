#!/bin/sh
set -eu

TELEMETRY_FILE="${1:-/root/cios/security/siege-intel/nation/telemetry.log}"
SEAL_LIMIT=34910
HEADROOM_FACTOR=0.8
MIN_CHUNKS=1
MAX_CHUNKS=64

if [ ! -f "$TELEMETRY_FILE" ]; then
    echo "ERROR: Telemetry file not found: $TELEMETRY_FILE" >&2
    exit 1
fi

ROWS=$(wc -l < "$TELEMETRY_FILE")

if [ "$ROWS" -eq 0 ]; then
    CHUNKS=1
else
    # Calculate chunks needed to keep rows per chunk under 80% of SEAL_LIMIT
    # chunks = ceil(ROWS / (SEAL_LIMIT * HEADROOM_FACTOR))
    # Using integer arithmetic: ceil(a/b) = (a + b - 1) / b
    TARGET_ROWS=$(( SEAL_LIMIT * HEADROOM_FACTOR / 100 ))
    if [ "$TARGET_ROWS" -lt 1 ]; then
        TARGET_ROWS=1
    fi
    CHUNKS=$(( (ROWS + TARGET_ROWS - 1) / TARGET_ROWS ))
fi

# Clamp chunks
if [ "$CHUNKS" -lt "$MIN_CHUNKS" ]; then
    CHUNKS=$MIN_CHUNKS
fi
if [ "$CHUNKS" -gt "$MAX_CHUNKS" ]; then
    CHUNKS=$MAX_CHUNKS
fi

echo "Telemetry rows: $ROWS"
echo "Calculated chunks: $CHUNKS"

# Placeholder for actual matching logic
# In production, this would invoke the matcher with the calculated chunk count
echo "MATCHER_INVOKED chunks=$CHUNKS"

exit 0
