#!/bin/sh
set -e
exec 2>&1
/opt/cios/run_match.sh
echo "exit=$?"
