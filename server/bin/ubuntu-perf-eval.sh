#!/bin/bash
# Daily Ubuntu performance evaluator. No secrets. Reversible tuning only.
set -uo pipefail
export TZ=America/New_York
export HOME="${HOME:-/root}"
export CIOS="${CIOS:-/root/cios}"
export STATE="${STATE:-$CIOS/state}"
if [ -d /home/ec2-user ] && [ ! -f /root/cios/queue/queue.db ]; then
  echo "$(date '+%F %T %Z') refuse: perf-eval runs on Ubuntu only"
  exit 0
fi
exec /usr/bin/python3 "$CIOS/bin/cios-perf-eval" "$@"
