#!/bin/sh
# Diagnostic wrapper for cios-otan-match.service
# Logs environment and captures failure details for root-cause analysis

set -eu

LOG_FILE="/var/log/cios-otan-match-diagnose.log"
exec >>"$LOG_FILE" 2>&1

echo "=== $(date -u +%Y-%m-%dT%H:%M:%SZ) START ==="
echo "PWD: $(pwd)"
echo "USER: $(whoami)"
echo "PATH: $PATH"
echo "ENV:"
env | sort
echo "---"

# Run the actual match script with full tracing
if [ -x ./run_match.sh ]; then
    ./run_match.sh
    EXIT_CODE=$?
else
    echo "ERROR: run_match.sh not found or not executable"
    EXIT_CODE=127
fi

echo "=== EXIT CODE: $EXIT_CODE ==="
echo "=== $(date -u +%Y-%m-%dT%H:%M:%SZ) END ==="
exit $EXIT_CODE
