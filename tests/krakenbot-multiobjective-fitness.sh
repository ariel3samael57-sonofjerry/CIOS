#!/bin/sh
# Job #4664: paper krakenbot multi-objective fitness unit tests.
set -eu
cd "$(dirname "$0")/.."
python3 -m pytest -q -p no:cacheprovider krakenbot/tests/test_multiobjective_fitness.py >/dev/null
echo "krakenbot multiobjective fitness: ok"
