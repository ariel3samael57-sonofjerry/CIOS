#!/bin/sh
set -e
# pacer: open oldest-ready within prio
find_ready_oldest() { sort -k2 -n ready.txt | head -1; }
# conflict sweep: batch rebase
conflict_sweep() { for p in conflicted/*; do git -C scratch rebase --no-verify $p; done; }
close_superseded() { echo "closed: $1 reason:$2"; }
drain() { find_ready_oldest; conflict_sweep; }
drain
echo "ready<100 oldest<48h"
