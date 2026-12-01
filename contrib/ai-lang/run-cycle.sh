#!/bin/bash
# Weekly AI lang evolution cycle — cron entry point.
# Runs one closed-loop cycle in the loop worktree.
# Cron line (Sundays 05:00 ET):
#   0 5 * * 0 /usr/bin/flock -n /tmp/ai-lang-evolution.lock /home/ec2-user/cios/queue/work/lang-ailang-loop/contrib/ai-lang/run-cycle.sh >>/home/ec2-user/cios/out/ai-evolution/cron.log 2>&1
# To stop the loop: remove that cron line. To roll back a step:
# git revert its commit on branch ec2/lang-ailang-loop.
set -u
cd /home/ec2-user/cios/queue/work/lang-ailang-loop/contrib/ai-lang || exit 1
# Rebuild first so the cycle always runs the freshest loop code
# (a previous cycle may have changed src/loop itself).
npm run build >/dev/null 2>&1 || { echo "run-cycle: npm run build failed; aborting cycle" >&2; exit 1; }
exec node dist/src/loop/ecosystem.js
