#!/bin/bash
# check-service.sh
SERVICE="httpd"
PORT="80"

echo "=== Service Status: $SERVICE ==="
systemctl is-active $SERVICE

echo ""
echo "=== Port $PORT Listening? ==="
ss -tulpn | grep ":$PORT "
