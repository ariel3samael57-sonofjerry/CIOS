#!/bin/bash
# SCOUT COMMANDO (MARINER) — codename DAFNA. Patrol runner.
# collector (host facts) -> Recon scout (reasoning) -> report (MD + alerts).
set -euo pipefail
cd /root/cios/security/recon-scout
mkdir -p /root/cios/state/scout-commando
exec >> /root/cios/state/scout-commando/run.log 2>&1
echo "=== DAFNA patrol $(date -u +%FT%TZ) ==="
python3 collector.py
python3 /root/cios/languages/Recon/recon-0.6/recon.py check scout_commando_mariner.recon
/usr/bin/time -f "recon_run_s=%e maxrss_kb=%M" python3 /root/cios/languages/Recon/recon-0.6/recon.py run scout_commando_mariner.recon > patrol-output.txt
python3 report.py
echo "=== DAFNA patrol complete $(date -u +%FT%TZ) ==="
