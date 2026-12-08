#!/bin/sh
# Job #4753: paper krakenbot fat-tail position sizing stress tests.
set -eu
cd "$(dirname "$0")/.."
python3 -m pytest -q -p no:cacheprovider krakenbot/tests/test_fat_tail_sizing.py >/dev/null
echo "krakenbot fat tail sizing: ok"
