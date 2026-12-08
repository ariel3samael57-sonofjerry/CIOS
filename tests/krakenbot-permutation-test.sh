#!/bin/sh
# Jobs #5671/#5387/#5848/#6172/#6296: paper permutation significance test tests.
set -eu
cd "$(dirname "$0")/.."
python3 -m pytest -q -p no:cacheprovider krakenbot/tests/test_permutation_test.py >/dev/null
echo "krakenbot permutation test: ok"
