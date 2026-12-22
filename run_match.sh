#!/bin/sh
ulimit -v 300000
exec ./nation_match.seal "$@" 2>&1 | tee /var/log/cios-otan-match.log
