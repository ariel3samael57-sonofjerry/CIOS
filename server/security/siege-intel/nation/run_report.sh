#!/bin/bash
# SEAL SIEGE Nation-State Threat Defense — weekly report.
set -euo pipefail
cd /root/cios/security/siege-intel/nation
mkdir -p /root/cios/state/nation-threat
exec >> /root/cios/state/nation-threat/report.log 2>&1
echo "=== nation report $(date -u +%FT%TZ) ==="
python3 nation_report.py
echo "=== nation report complete $(date -u +%FT%TZ) ==="
