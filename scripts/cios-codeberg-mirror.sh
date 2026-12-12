#!/bin/sh
set -e
GIT_SSH_COMMAND='ssh -i /root/.ssh/cios_codeberg_mirror -o StrictHostKeyChecking=accept-new' git remote add codeberg git@codeberg.org:ariel3samael57-sonofjerry/CIOS.git || true
GIT_SSH_COMMAND='ssh -i /root/.ssh/cios_codeberg_mirror -o StrictHostKeyChecking=accept-new' git push --mirror codeberg
origin_sha=$(git rev-parse origin/main)
codeberg_sha=$(GIT_SSH_COMMAND='ssh -i /root/.ssh/cios_codeberg_mirror -o StrictHostKeyChecking=accept-new' git ls-remote codeberg main | cut -f1)
test "$origin_sha" = "$codeberg_sha" || echo "drift detected" | logger -t cios-mirror
if [ -d ../ember-quest ]; then
  (cd ../ember-quest && GIT_SSH_COMMAND='ssh -i /root/.ssh/cios_codeberg_mirror -o StrictHostKeyChecking=accept-new' git push --mirror codeberg) || echo "Ember-Quest Codeberg repo not ready"
fi
