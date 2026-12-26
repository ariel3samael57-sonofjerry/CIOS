#!/bin/bash
# Weekly Ubuntu security updates. Sunday 4:00 AM Eastern.
# Security patches only. NEVER reboots automatically.
# If a reboot is needed, flag it and alert the Telegram channel.
set -u
. /root/cios/bin/cios-admin-ubuntu.env
LOCK="$LOCKDIR/ubuntu-security-update.lock"
exec 9>"$LOCK"
flock -n 9 || { echo "$(date '+%Y-%m-%d %H:%M:%S %Z') skip: already running" >>"$ADMIN_LOG"; exit 0; }

LOG="$OUT/admin/ubuntu-security-update.log"
REBOOT_FLAG="$STATE/reboot-needed"
NOTIFY="$CIOS/bin/tg-notify"
mkdir -p "$(dirname "$LOG")"
log_s() { printf '%s %s\n' "$(date '+%Y-%m-%d %H:%M:%S %Z')" "$*" | tee -a "$LOG" "$ADMIN_LOG"; }

if ! disk_guard 85 ubuntu-security-update; then
  exit 0
fi

export DEBIAN_FRONTEND=noninteractive
export NEEDRESTART_MODE=l
# Pin "no automatic reboot" in a drop-in so cron and manual runs both honor it.
mkdir -p /etc/apt/apt.conf.d
printf '%s
'   'Unattended-Upgrade::Automatic-Reboot "false";'   'Unattended-Upgrade::Automatic-Reboot-WithUsers "false";'   > /etc/apt/apt.conf.d/99cios-no-reboot
# Security origins only (script intent): allowing main made UA spend
# hours sanity-checking the whole resolute release completion
# (518 upgradable 2026-12-21) and fail. Release completion + reboot
# is a deliberate human decision, not a weekly cron action.
# Blacklist 2026-12-21: held security pkgs whose deps pull non-security
# release-completion packages, openssh-* 9.6->10.2 jump held for a
# deliberate window, gnupg/packagekit sanity checks burn hours
# mid-release. Remove blacklist at release completion.
printf '%s\n' '#clear Unattended-Upgrade::Allowed-Origins;' 'Unattended-Upgrade::Allowed-Origins:: "Ubuntu:resolute-security";' '#clear Unattended-Upgrade::Package-Blacklist;' 'Unattended-Upgrade::Package-Blacklist:: "build-essential";' 'Unattended-Upgrade::Package-Blacklist:: "cloud-init";' 'Unattended-Upgrade::Package-Blacklist:: "libgd3";' 'Unattended-Upgrade::Package-Blacklist:: "librados2";' 'Unattended-Upgrade::Package-Blacklist:: "librbd1";' 'Unattended-Upgrade::Package-Blacklist:: "libudisks2-0";' 'Unattended-Upgrade::Package-Blacklist:: "linux-headers-generic";' 'Unattended-Upgrade::Package-Blacklist:: "linux-headers-virtual";' 'Unattended-Upgrade::Package-Blacklist:: "linux-image-virtual";' 'Unattended-Upgrade::Package-Blacklist:: "linux-virtual";' 'Unattended-Upgrade::Package-Blacklist:: "python3-twisted";' 'Unattended-Upgrade::Package-Blacklist:: "sudo";' 'Unattended-Upgrade::Package-Blacklist:: "udisks2";' 'Unattended-Upgrade::Package-Blacklist:: "openssh-client";' 'Unattended-Upgrade::Package-Blacklist:: "openssh-server";' 'Unattended-Upgrade::Package-Blacklist:: "openssh-sftp-server";' 'Unattended-Upgrade::Package-Blacklist:: "gnupg.*";' 'Unattended-Upgrade::Package-Blacklist:: "gpg.*";' 'Unattended-Upgrade::Package-Blacklist:: "dirmngr";' 'Unattended-Upgrade::Package-Blacklist:: "keyboxd";' 'Unattended-Upgrade::Package-Blacklist:: "packagekit.*";' 'Unattended-Upgrade::Package-Blacklist:: ".*packagekit.*";' > /etc/apt/apt.conf.d/99cios-security-only

log_s "apt-get update starting (kernel=$(uname -r))"
if ! apt-get update -y -o DPkg::Lock::Timeout=1800 -o Dpkg::Options::=--force-confold >>"$LOG" 2>&1; then
  log_s "apt-get update failed"
  exit 1
fi

if command -v unattended-upgrade >/dev/null 2>&1; then
  # No dry-run: with the large held-back set it burned 15+ min CPU in
  # debug mode on 2026-12-21 before the real run even started, and the
  # real unattended-upgrade logs the same decisions itself.
  log_s "unattended-upgrade starting (no automatic reboot)"
  # System apt-daily-upgrade may hold the apt lock at our start time
  # (2026-12-20 04:00 EST: exit 1 lock already taken). Wait it out
  # with bounded retries instead of failing the unit.
  rc=1; attempt=0
  while [ "$attempt" -lt 30 ]; do
    attempt=$((attempt+1))
    ua_out="$(mktemp)"
    unattended-upgrade >"$ua_out" 2>&1
    rc=$?
    if [ "$rc" -eq 0 ]; then
      cat "$ua_out" >>"$LOG"; rm -f "$ua_out"
      log_s "unattended-upgrade finished OK"
      break
    fi
    cat "$ua_out" >>"$LOG"
    if grep -qi "lock file is already taken" "$ua_out" && [ "$attempt" -lt 30 ]; then
      rm -f "$ua_out"
      log_s "apt lock held by another process; waiting 60s (attempt $attempt/30)"
      sleep 60; continue
    fi
    rm -f "$ua_out"; break
  done
  if [ "$rc" -ne 0 ]; then
    log_s "unattended-upgrade failed (exit $rc)"
  fi
else
  log_s "unattended-upgrade not installed; no packages changed"
  rc=0
fi

reason=""
if [ -f /var/run/reboot-required ]; then
  reason="$(tr '\n' ' ' < /var/run/reboot-required)"
  if [ -f /var/run/reboot-required.pkgs ]; then
    reason="${reason} packages: $(tr '\n' ' ' < /var/run/reboot-required.pkgs)"
  fi
fi

if [ -n "$reason" ]; then
  printf 'Ubuntu reboot required after security updates. Not rebooting automatically. %s Checked %s.\n' \
    "$reason" "$(date '+%Y-%m-%d %H:%M:%S %Z')" >"$REBOOT_FLAG"
  log_s "REBOOT NEEDED (flagged in $REBOOT_FLAG); not rebooting"
  if [ -x "$NOTIFY" ]; then
    HOME=/root CIOS="$CIOS" TZ=America/New_York "$NOTIFY" --kind alert \
      --dedupe "ubuntu-reboot-needed-$(date '+%Y-%m-%d')" \
      "Grok: Ubuntu needs a reboot after security updates ($reason). I will not reboot it. Say if you want it scheduled." \
      >>"$LOG" 2>&1 || log_s "tg-notify failed (reboot still flagged, not rebooted)"
  fi
else
  rm -f "$REBOOT_FLAG"
  log_s "no reboot required"
fi
exit "$rc"
