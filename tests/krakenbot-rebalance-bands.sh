#!/bin/sh
# Jobs #5988/#6194: paper rebalancing-band simulator tests.
set -eu
cd "$(dirname "$0")/.."
python3 -m pytest -q -p no:cacheprovider krakenbot/tests/test_rebalance_bands.py >/dev/null
echo "krakenbot rebalance bands: ok"
