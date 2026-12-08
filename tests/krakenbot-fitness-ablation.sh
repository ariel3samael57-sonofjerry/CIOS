#!/bin/sh
# Jobs #3505/#3647: paper evolve fitness ablation test suite.
set -eu
cd "$(dirname "$0")/.."
python3 -m pytest -q -p no:cacheprovider krakenbot/tests/test_fitness_ablation.py >/dev/null
echo "krakenbot fitness ablation: ok"
