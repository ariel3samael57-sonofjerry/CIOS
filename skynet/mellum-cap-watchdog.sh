#!/bin/sh
# SPDX-License-Identifier: Apache-2.0
# Mellum cap watchdog: asserts systemd unit caps and token limits each cycle.
# Auto-restores drop-in on drift. Transition-only alert. No LLM lane.

set -eu

UNIT="mellum.service"
DROPIN_DIR="/etc/systemd/system/${UNIT}.d"
DROPIN_FILE="${DROPIN_DIR}/99-caps.conf"
LOG_FILE="/var/log/skynet.log"
ALERT_FILE="/run/mellum-cap-alert"
STATE_FILE="/run/mellum-cap-state"

log() {
    printf '%s %s\n' "$(date -Is)" "$*" >>"${LOG_FILE}"
}

read_cap() {
    systemctl show "${UNIT}" -p "$1" --value 2>/dev/null || echo ""
}

write_dropin() {
    mkdir -p "${DROPIN_DIR}"
    cat >"${DROPIN_FILE}" <<EOF
[Service]
CPUQuota=200%
MemoryMax=10G
Nice=10
EOF
    systemctl daemon-reload
}

check_caps() {
    local cpuquota memorymax nice
    cpuquota=$(read_cap CPUQuota)
    memorymax=$(read_cap MemoryMax)
    nice=$(read_cap Nice)

    log "CAPS cpuquota=${cpuquota} memorymax=${memorymax} nice=${nice}"

    local drift=0
    [ "${cpuquota}" = "200%" ] || drift=1
    [ "${memorymax}" = "10737418240" ] || drift=1
    [ "${nice}" = "10" ] || drift=1

    if [ "${drift}" -eq 1 ]; then
        log "DRIFT detected, restoring drop-in"
        write_dropin
        systemctl restart "${UNIT}"
        echo "drift" >"${STATE_FILE}"
        return 1
    fi
    return 0
}

check_tokens() {
    local tokens_used tokens_limit
    tokens_used=$(cat /sys/fs/cgroup/mellum/token.usage 2>/dev/null || echo 0)
    tokens_limit=$(cat /sys/fs/cgroup/mellum/token.max 2>/dev/null || echo 0)

    log "TOKENS used=${tokens_used} limit=${tokens_limit}"

    if [ "${tokens_limit}" -gt 0 ] && [ "${tokens_used}" -gt "${tokens_limit}" ]; then
        log "TOKEN CAP EXCEEDED"
        echo "token_exceeded" >"${STATE_FILE}"
        return 1
    fi
    return 0
}

transition_alert() {
    local prev_state curr_state
    prev_state=$(cat "${STATE_FILE}" 2>/dev/null || echo "clean")
    curr_state="$1"

    if [ "${prev_state}" != "${curr_state}" ]; then
        log "STATE_TRANSITION ${prev_state} -> ${curr_state}"
        echo "${curr_state}" >"${ALERT_FILE}"
    fi
    echo "${curr_state}" >"${STATE_FILE}"
}

main() {
    local overall=0

    check_caps || overall=1
    check_tokens || overall=1

    if [ "${overall}" -eq 0 ]; then
        transition_alert "clean"
    else
        transition_alert "degraded"
    fi

    log "CYCLE_COMPLETE overall=${overall}"
}

main "$@"

# vi: ft=sh ts=4 sw=4 et
