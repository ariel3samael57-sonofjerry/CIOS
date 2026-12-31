#!/bin/sh
# Contabo watchdog - runs on EC2 jump host every 15min via systemd timer
# Checks Contabo security-baseline mtime + mesh reachability
# Alerts via Telegram once if stale >2h (transition-only)
# Paper-only, no mainnet, no firewall changes, shadow executed=false

set -eu

CONTABO_BASELINE="/mnt/contabo/security-baseline"
MESH_PEER="contabo-mesh"
TELEGRAM_BOT_TOKEN="${TELEGRAM_BOT_TOKEN:-}"
TELEGRAM_CHAT_ID="${TELEGRAM_CHAT_ID:-}"
STATE_FILE="/var/lib/cios/contabo-watchdog.state"
STALE_THRESHOLD=$((2 * 60 * 60))  # 2 hours in seconds

log() {
    logger -t contabo-watchdog "$*"
}

send_telegram() {
    [ -n "$TELEGRAM_BOT_TOKEN" ] && [ -n "$TELEGRAM_CHAT_ID" ] || return 0
    curl -sS -X POST "https://api.telegram.org/bot${TELEGRAM_BOT_TOKEN}/sendMessage" \
        -d chat_id="${TELEGRAM_CHAT_ID}" \
        -d text="$1" \
        -d parse_mode="Markdown" >/dev/null || true
}

read_state() {
    [ -f "$STATE_FILE" ] && cat "$STATE_FILE" || echo "unknown"
}

write_state() {
    mkdir -p "$(dirname "$STATE_FILE")"
    echo "$1" > "$STATE_FILE"
}

check_baseline_mtime() {
    [ -f "$CONTABO_BASELINE" ] || return 1
    local now=$(date +%s)
    local mtime=$(stat -c %Y "$CONTABO_BASELINE" 2>/dev/null || stat -f %m "$CONTABO_BASELINE" 2>/dev/null)
    [ $((now - mtime)) -le $STALE_THRESHOLD ]
}

check_mesh_reachability() {
    ping -c 1 -W 2 "$MESH_PEER" >/dev/null 2>&1
}

main() {
    local baseline_ok=0
    local mesh_ok=0
    local overall_ok=0

    check_baseline_mtime && baseline_ok=1
    check_mesh_reachability && mesh_ok=1

    [ $baseline_ok -eq 1 ] && [ $mesh_ok -eq 1 ] && overall_ok=1

    local prev_state=$(read_state)
    local new_state=$([ $overall_ok -eq 1 ] && echo "healthy" || echo "stale")

    if [ "$prev_state" != "$new_state" ]; then
        case "$new_state" in
            stale)
                log "ALERT: Contabo baseline stale or mesh unreachable (baseline_ok=$baseline_ok mesh_ok=$mesh_ok)"
                send_telegram "🚨 *Contabo Watchdog Alert*\nBaseline mtime stale or mesh unreachable\nbaseline_ok: $baseline_ok\nmesh_ok: $mesh_ok"
                ;;
            healthy)
                log "CLEAR: Contabo baseline fresh and mesh reachable"
                send_telegram "✅ *Contabo Watchdog Clear*\nBaseline fresh and mesh reachable"
                ;;
        esac
        write_state "$new_state"
    fi

    log "Check complete: baseline_ok=$baseline_ok mesh_ok=$mesh_ok state=$new_state"
}

main "$@"
