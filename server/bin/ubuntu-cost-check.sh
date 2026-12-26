#!/bin/bash
# Monthly Ubuntu host inventory / cost check. Does not change instance type.
# Does not create or request AWS credentials.
set -u
. /root/cios/bin/cios-admin-ubuntu.env
LOCK="$LOCKDIR/ubuntu-cost-check.lock"
exec 9>"$LOCK"
flock -n 9 || { echo "$(date '+%Y-%m-%d %H:%M:%S %Z') skip: already running" >>"$ADMIN_LOG"; exit 0; }

REPORT="$OUT/admin/ubuntu-cost-check-$(date '+%Y-%m').md"
LOG="$OUT/admin/ubuntu-cost-check.log"
mkdir -p "$(dirname "$REPORT")"
log_c() { printf '%s %s\n' "$(date '+%Y-%m-%d %H:%M:%S %Z')" "$*" | tee -a "$LOG" "$ADMIN_LOG"; }

{
  echo "# Ubuntu cost / inventory check — $(date '+%Y-%m-%d %H:%M:%S %Z')"
  echo
  echo "Host: $(hostname)"
  echo "Kernel: $(uname -r)"
  echo "Uptime: $(uptime -p 2>/dev/null || uptime)"
  echo "vCPU: $(nproc)"
  echo
  echo "## Memory"
  free -h
  echo
  echo "## Disk"
  df -h /
  echo
  echo "## CIOS usage"
  du -sh /root/cios /root/cios/queue /root/cios/backups /root/cios/out /root/cios/models 2>/dev/null || true
  echo
  echo "## Instance metadata"
  # Best-effort IMDS only. Never prints tokens. Never changes instance type.
  TYPE=""
  if command -v curl >/dev/null 2>&1; then
    tok="$(curl -sS -m 2 -X PUT 'http://169.254.169.254/latest/api/token' -H 'X-aws-ec2-metadata-token-ttl-seconds: 60' 2>/dev/null || true)"
    if [ -n "$tok" ]; then
      TYPE="$(curl -sS -m 2 -H "X-aws-ec2-metadata-token: $tok" http://169.254.169.254/latest/meta-data/instance-type 2>/dev/null || true)"
      iid="$(curl -sS -m 2 -H "X-aws-ec2-metadata-token: $tok" http://169.254.169.254/latest/meta-data/instance-id 2>/dev/null || true)"
      az="$(curl -sS -m 2 -H "X-aws-ec2-metadata-token: $tok" http://169.254.169.254/latest/meta-data/placement/availability-zone 2>/dev/null || true)"
      echo "- Instance id: ${iid:-unknown}"
      echo "- Instance type: ${TYPE:-unknown} (not changed)"
      echo "- Availability zone: ${az:-unknown}"
    else
      echo "No AWS IMDS token (this may not be an AWS VM, or IMDS is off). No credential was created."
    fi
  fi
  echo
  echo "This report is informational. Instance type is never changed by this job."
} >"$REPORT"
log_c "ubuntu cost-check wrote $REPORT (type=${TYPE:-unknown})"
cat "$REPORT"
exit 0
