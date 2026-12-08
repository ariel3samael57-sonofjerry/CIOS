#!/bin/sh
# Job #5090: paper krakenbot losing-streak study tests.
set -eu
cd "$(dirname "$0")/.."
python3 -m pytest -q -p no:cacheprovider krakenbot/tests/test_streaks.py >/dev/null
echo "krakenbot streaks: ok"
