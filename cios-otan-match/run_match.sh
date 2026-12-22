#!/bin/sh
set -eu

LOG_FILE="/var/log/cios-otan-match.log"

log() {
    echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) $1" >> "$LOG_FILE"
}

log "START"

if [ ! -f "/etc/cios/nation_match.seal" ]; then
    log "ERROR: nation_match.seal missing"
    exit 1
fi

log "SUCCESS"
exit 0
