#!/bin/sh
# Jobs #5114/#4767/#5798: paper partial profit-target scaling tests.
set -eu
cd "$(dirname "$0")/.."
python3 -m pytest -q -p no:cacheprovider krakenbot/tests/test_partial_profit.py >/dev/null
echo "krakenbot partial profit: ok"
