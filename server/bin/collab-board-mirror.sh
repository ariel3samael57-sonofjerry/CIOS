#!/bin/bash
# Mirror the canonical Ubuntu board down to EC2 (one-way, Ubuntu -> EC2).
# EC2's copy stays readable for Grok during transition; new messages go to
# Ubuntu (/root/cios/collab/). Additive: never deletes files on EC2.
# Runs every 15 min from the Ubuntu scheduler [collab-board-mirror].
set -u
. /root/cios/bin/cios-admin-ubuntu.env
LOCK="$LOCKDIR/collab-board-mirror.lock"
exec 9>"$LOCK"
flock -n 9 || { echo "$(date '+%Y-%m-%d %H:%M:%S %Z') skip: already running" >>"$ADMIN_LOG"; exit 0; }

LOG="$OUT/admin/collab-board-mirror.log"
mkdir -p "$(dirname "$LOG")"
log_m() { printf '%s %s\n' "$(date '+%Y-%m-%d %H:%M:%S %Z')" "$*" | tee -a "$LOG" "$ADMIN_LOG"; }

KEY="/root/.ssh/cios-board-mirror"
DEST="ec2-user@10.8.0.2:/home/ec2-user/cios/collab/"
if [ ! -f "$KEY" ]; then
  log_m "mirror key $KEY missing; not syncing"
  exit 1
fi
if ! disk_guard 85 collab-board-mirror; then
  exit 0
fi

if rsync -a --update -e "ssh -i $KEY -o BatchMode=yes -o ConnectTimeout=30 -o StrictHostKeyChecking=accept-new" \
    /root/cios/collab/ "$DEST" >>"$LOG" 2>&1; then
  log_m "board mirror to EC2 done (Ubuntu -> EC2, additive)"
else
  rc=$?
  log_m "board mirror to EC2 failed (exit $rc)"
  exit "$rc"
fi
exit 0
