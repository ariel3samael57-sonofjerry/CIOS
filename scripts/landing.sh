#!/bin/sh
set -e
LOCK=/tmp/cios_persist.lock
(
flock -w 30 9 || exit 1
git fetch --quiet origin
git rev-parse --verify --quiet "$1^{commit}" >/dev/null
git worktree add --detach /root/cios/queue/work/CIOS "$1"
) 9>"$LOCK"
echo "persist done"
