#!/bin/sh
# Jobs #6016/#4878/#5181: paper fee-level sensitivity tests.
set -eu
cd "$(dirname "$0")/.."
python3 -m pytest -q -p no:cacheprovider krakenbot/tests/test_fee_levels.py >/dev/null
echo "krakenbot fee levels: ok"
