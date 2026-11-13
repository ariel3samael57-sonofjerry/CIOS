#!/bin/bash
# universal-update.sh
LOG_FILE="/var/log/os-update-$(date +%F).log"

echo "--- Update started at $(date) ---" >> "$LOG_FILE"

if command -v dnf &> /dev/null; then
    # Amazon Linux 2023 / Fedora
    dnf update -y >> "$LOG_FILE" 2>&1
elif command -v yum &> /dev/null; then
    # Amazon Linux 2 / RHEL
    yum update -y >> "$LOG_FILE" 2>&1
elif command -v apt-get &> /dev/null; then
    # Ubuntu / Debian
    apt-get update -y >> "$LOG_FILE" 2>&1
    apt-get upgrade -y >> "$LOG_FILE" 2>&1
else
    echo "Unsupported package manager" >> "$LOG_FILE"
    exit 1
fi

echo "--- Update finished at $(date) with exit code $? ---" >> "$LOG_FILE"
