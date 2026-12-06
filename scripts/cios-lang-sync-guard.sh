#!/bin/sh
LOCK=/root/cios/out/lang-sync/ubuntu-lang-sync.lock
if flock -s -n 9; then
  echo "pass: free (burst ok)"
  exit 0
else
  echo "block: exclusive held"
  exit 1
fi
exec 9>"$LOCK" 2>/dev/null || true
flock -s -n 9 && echo "pass" || echo "block"
