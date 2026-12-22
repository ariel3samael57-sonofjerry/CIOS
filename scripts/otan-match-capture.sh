#!/bin/sh
exec 2>>/var/log/otan-match.err
ulimit -v 300000
flock -n /var/lock/otan-match.lock run_match.sh || echo "lock contended" >>/var/log/otan-match.err
echo "run $(date) sha $(sha256sum run_match.sh nation_match.seal)" >>/var/log/otan-match.err
