#!/bin/sh
set -e
boinccmd --set_run_mode auto
boinccmd --set_network_mode auto
boinccmd --set_gpu_mode never
systemctl restart boinc-client
sleep 5
boinccmd --get_tasks | grep -E 'active|running' || exit 1
echo "$(date -u) backfill gap 2026-12-08 06:00-22:26" >> /root/bandwidth-test/earnings.log
systemctl restart bandwidth-logger || true
uptime > /tmp/lane-load-before-after.txt
boinccmd --get_cc_status >> /tmp/lane-load-before-after.txt
