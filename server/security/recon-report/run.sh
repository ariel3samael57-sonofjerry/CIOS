#!/bin/bash
# CIOS System Service Report — Recon formatter + Seal intel digest.
# collector (host facts) -> Seal intel digest -> Recon report -> Telegram.
# Read-only reporting; rest shield respected by 08:00 ET timers + tg-notify.
set -euo pipefail
MODE="${1:-daily}"
cd /root/cios/security/recon-report
mkdir -p /root/cios/state/system-report
exec >> /root/cios/state/system-report/run.log 2>&1
echo "=== System Service Report ($MODE) $(date -u +%FT%TZ) ==="
# Refresh Seal intel inputs first when the programs are present (bounded, non-fatal).
if [ -f /root/cios/security/siege-intel/campaign_dossier.seal ]; then
  (cd /root/cios/security/siege-intel && timeout 120 python3 /root/cios/repo/contrib/seal/sealc.py run campaign_dossier.seal > /root/cios/state/system-report/campaign-refresh.log 2>&1) || echo "campaign refresh failed (using last verdict)"
fi
if [ -f /root/cios/security/siege-intel/feed_correlator.seal ]; then
  (cd /root/cios/security/siege-intel && timeout 120 python3 /root/cios/repo/contrib/seal/sealc.py run feed_correlator.seal > /root/cios/state/system-report/feed-refresh.log 2>&1) || echo "feed refresh failed (using last verdict)"
fi
# Collect host facts + intel input once, after the Seal verdict refresh.
python3 collector.py "$MODE"
python3 /root/cios/repo/contrib/seal/sealc.py check intel_digest.seal
python3 /root/cios/repo/contrib/seal/sealc.py run intel_digest.seal
python3 /root/cios/languages/Recon/recon-0.6/recon.py check system_service_report.recon
/usr/bin/time -f "recon_run_s=%e maxrss_kb=%M" python3 /root/cios/languages/Recon/recon-0.6/recon.py run system_service_report.recon > recon-output.txt
python3 send_report.py "$MODE"
echo "=== System Service Report complete $(date -u +%FT%TZ) ==="
