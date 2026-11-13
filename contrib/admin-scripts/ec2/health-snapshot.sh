#!/bin/bash
# health-snapshot.sh
REPORT_DIR="/var/log/health-reports"
mkdir -p "$REPORT_DIR"
REPORT_FILE="$REPORT_DIR/health-$(date +%F-%H%M).log"

{
    echo "=== Health Snapshot: $(date) ==="
    echo "--- Uptime & Load ---"
    uptime
    echo ""
    echo "--- Memory Usage ---"
    free -h
    echo ""
    echo "--- Top 5 CPU Processes ---"
    ps -eo pid,ppid,cmd,%cpu --sort=-%cpu | head -n 6
    echo ""
    echo "--- Disk Usage ---"
    df -h
} > "$REPORT_FILE" 2>&1
