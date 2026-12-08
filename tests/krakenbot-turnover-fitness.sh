#!/bin/sh
# Jobs #1994/#4707: paper evolve turnover-penalty fitness tests.
set -eu
cd "$(dirname "$0")/.."
python3 -m pytest -q -p no:cacheprovider krakenbot/tests/test_turnover_fitness.py >/dev/null
echo "krakenbot turnover fitness: ok"
