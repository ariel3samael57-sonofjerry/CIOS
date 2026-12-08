#!/bin/sh
# Jobs #5421/#5237/#4922: paper Chaikin money flow tests.
set -eu
cd "$(dirname "$0")/.."
python3 -m pytest -q -p no:cacheprovider krakenbot/tests/test_chaikin_money_flow.py >/dev/null
echo "krakenbot chaikin money flow: ok"
