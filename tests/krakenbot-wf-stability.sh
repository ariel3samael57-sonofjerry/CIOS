#!/bin/sh
# Jobs #3501/#3648: paper krakenbot walk-forward parameter stability tests.
set -eu
cd "$(dirname "$0")/.."
python3 -m pytest -q -p no:cacheprovider krakenbot/tests/test_wf_stability.py >/dev/null
echo "krakenbot wf stability: ok"
