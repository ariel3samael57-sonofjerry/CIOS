#!/bin/bash
# Weekly dnf security updates. Sunday 4:00 AM Eastern.
# Never reboots automatically. Flags reboot-needed in ~/cios/state/reboot-needed
# (picked up by the health watchdog).
set -u
. /home/ec2-user/cios/bin/cios-admin.env
LOCK="$LOCKDIR/security-update.lock"
exec 9>"$LOCK"
flock -n 9 || { echo "$(date '+%Y-%m-%d %H:%M:%S %Z') skip: already running" >>"$ADMIN_LOG"; exit 0; }

LOG="$OUT/admin/security-update.log"
mkdir -p "$(dirname "$LOG")"
log_s() { printf '%s %s\n' "$(date '+%Y-%m-%d %H:%M:%S %Z')" "$*" | tee -a "$LOG" "$ADMIN_LOG"; }

if ! disk_guard 85 security-update; then
  exit 0
fi

log_s "dnf upgrade --security -y starting (kernel=$(uname -r))"
# Log the plan first (no changes) so the weekly record shows what was pending.
sudo dnf check-update --security >>"$LOG" 2>&1 || true
if sudo dnf upgrade --security -y >>"$LOG" 2>&1; then
  log_s "dnf upgrade --security finished OK"
  rc=0
else
  rc=$?
  log_s "dnf upgrade --security failed (exit $rc)"
fi

REBOOT_FLAG="$STATE/reboot-needed"
if command -v needs-restarting >/dev/null 2>&1; then
  if ! needs-restarting -r >>"$LOG" 2>&1; then
    printf 'needs-restarting -r: a reboot is required after security updates (kernel or core libs). Not rebooting automatically. Checked %s.\n' \
      "$(date '+%Y-%m-%d %H:%M:%S %Z')" >"$REBOOT_FLAG"
    log_s "REBOOT NEEDED (flagged in $REBOOT_FLAG); not rebooting"
  else
    rm -f "$REBOOT_FLAG"
    log_s "no reboot required"
  fi
else
  # Fallback: running kernel vs newest installed kernel package.
  running="$(uname -r)"
  newest="$(rpm -q kernel --qf '%{VERSION}-%{RELEASE}.%{ARCH}\n' 2>/dev/null | sort -V | tail -1 || true)"
  if [ -n "$newest" ] && [ "$running" != "$newest" ]; then
    printf 'installed kernel %s differs from running %s. Not rebooting automatically. Checked %s.\n' \
      "$newest" "$running" "$(date '+%Y-%m-%d %H:%M:%S %Z')" >"$REBOOT_FLAG"
    log_s "REBOOT NEEDED (kernel $newest vs running $running); not rebooting"
  else
    log_s "needs-restarting not installed; running kernel $running looks current"
  fi
fi
exit "$rc"
