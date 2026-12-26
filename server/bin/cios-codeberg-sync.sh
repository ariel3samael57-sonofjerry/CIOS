#!/bin/bash
set -u
export GIT_SSH_COMMAND="ssh -i /root/.ssh/cios_codeberg_mirror -o IdentitiesOnly=yes -o UserKnownHostsFile=/root/.ssh/codeberg_known_hosts -o ServerAliveInterval=30"
MIRROR=/root/cios/state/codeberg-mirror.git
LOG=/root/cios/state/codeberg-sync.log
exec >>"$LOG" 2>&1
echo "== sync $(date -u +%FT%TZ) =="
if [ ! -d "$MIRROR" ]; then git -c core.hooksPath=/dev/null clone --mirror --quiet https://github.com/ariel3samael57-sonofjerry/CIOS.git "$MIRROR" || exit 1; fi
cd "$MIRROR" || exit 1
git remote set-url origin https://github.com/ariel3samael57-sonofjerry/CIOS.git
git remote add codeberg git@codeberg.org:arielsamael76/cios.git 2>/dev/null || git remote set-url codeberg git@codeberg.org:arielsamael76/cios.git
git fetch --prune origin "+refs/*:refs/*" || exit 1
# main first (fast, proves path), then all refs without pruning Codeberg-only legacy branches
git push codeberg "+refs/heads/main:refs/heads/main" || exit 1
# push branches in batches of 100 (single mega-push hangs in Codeberg ref processing)
git for-each-ref refs/heads --format="%(refname)" | split -l 100 - /tmp/cb-batch-
for b in /tmp/cb-batch-*; do
  refs=$(sed "s|refs/heads/|+refs/heads/|;s|$|:refs/heads/|" "$b" | awk "{print \$0 substr(\$0,13)}" )
  # simpler: build refspecs with python-free loop
  specs=""
  while read -r r; do n=${r#refs/heads/}; specs="$specs +refs/heads/$n:refs/heads/$n"; done < "$b"
  git push codeberg $specs || echo "batch $b failed (continuing)"
  rm -f "$b"
done
git push codeberg "+refs/tags/*:refs/tags/*" || echo "tags push failed (continuing)"
GH=$(git rev-parse refs/heads/main)
CB=$(git ls-remote codeberg refs/heads/main | cut -f1)
echo "github main $GH"
echo "codeberg main $CB"
[ "$GH" = "$CB" ] && echo "SYNC OK" || echo "SYNC DRIFT"
