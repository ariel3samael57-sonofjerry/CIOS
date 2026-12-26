#!/bin/bash
# Adam 2026-12-03 03:29 EST: run until xAI runs dry. Do NOT revert the cap.
LOG=/root/cios/out/xai-burn.log
echo "$(date) burn loop start (until-dry mode)" >> $LOG
LASTCOUNT=-1; FLAT=0
while true; do
  XLINE=$(python3 /root/cios/bin/xai-burn-xai.py 2>/dev/null || echo "0 False")
  COUNT=$(echo $XLINE | cut -d' ' -f1); BENCHED=$(echo $XLINE | cut -d' ' -f2)
  if [ "$BENCHED" = "True" ]; then echo "$(date) xAI benched count=$COUNT - idle-wait 300s (no lane spawn, no restart stampede)" >> $LOG; sleep 300; continue; fi
  for c in cios-dev-cycle cios-worker-b-cycle cios-worker-c-cycle cios-worker-d-cycle cios-worker-e-cycle cios-worker-f-cycle cios-worker-g-cycle cios-worker-h-cycle cios-worker-i-cycle cios-worker-j-cycle cios-worker-k-cycle cios-worker-l-cycle cios-worker-m-cycle cios-worker-n-cycle cios-worker-o-cycle cios-worker-p-cycle cios-worker-q-cycle cios-worker-r-cycle cios-worker-s-cycle cios-worker-t-cycle cios-worker-u-cycle cios-worker-v-cycle cios-priority-cycle cios-mesh-cycle; do
    nohup /root/cios/bin/$c >> /root/cios/out/cios-queue/burn-$c.log 2>&1 &
  done
  PEND=$(python3 /root/cios/bin/xai-burn-pend.py 2>/dev/null || echo 99)
  if [ "$PEND" -lt 40 ]; then timeout 600 /root/cios/bin/queue-planner >> /root/cios/out/cios-queue/planner.log 2>&1; fi
  XLINE=$(python3 /root/cios/bin/xai-burn-xai.py 2>/dev/null || echo "0 False")
  COUNT=$(echo $XLINE | cut -d' ' -f1); BENCHED=$(echo $XLINE | cut -d' ' -f2)
  echo "$(date) pending=$PEND xai_count=$COUNT benched=$BENCHED" >> $LOG
  if [ "$BENCHED" = "True" ]; then echo "$(date) xAI benched - runs dry, idle-wait" >> $LOG; sleep 300; continue; fi
  if [ "$COUNT" = "$LASTCOUNT" ]; then FLAT=$((FLAT+1)); else FLAT=0; LASTCOUNT=$COUNT; fi
  if [ "$FLAT" -ge 180 ]; then echo "$(date) xAI count flat 3h at $COUNT - runs dry, stopping" >> $LOG; break; fi
  sleep 15
done
echo "$(date) burn loop end (until-dry)" >> $LOG
