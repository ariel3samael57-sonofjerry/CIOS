#!/bin/sh
# Jobs #3522/#3645: paper evolve Monte Carlo robustness tester tests.
set -eu
cd "$(dirname "$0")/.."
python3 -m pytest -q -p no:cacheprovider krakenbot/tests/test_mc_robustness.py >/dev/null
echo "krakenbot mc robustness: ok"
