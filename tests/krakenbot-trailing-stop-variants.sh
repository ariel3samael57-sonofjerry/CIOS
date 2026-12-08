#!/bin/sh
# Job #4660: paper krakenbot trailing-stop variants harness unit tests.
set -eu
cd "$(dirname "$0")/.."
python3 -m pytest -q -p no:cacheprovider krakenbot/tests/test_trailing_stop_variants.py >/dev/null
echo "krakenbot trailing stop variants: ok"
