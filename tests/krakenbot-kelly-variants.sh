#!/bin/sh
# Jobs #5120/#5585/#6027: paper Kelly-criterion variants tests.
set -eu
cd "$(dirname "$0")/.."
python3 -m pytest -q -p no:cacheprovider krakenbot/tests/test_kelly_variants.py >/dev/null
echo "krakenbot kelly variants: ok"
