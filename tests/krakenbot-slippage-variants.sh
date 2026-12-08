#!/bin/sh
# Jobs #5036/#4652/#4848: paper slippage model variants tests.
set -eu
cd "$(dirname "$0")/.."
python3 -m pytest -q -p no:cacheprovider krakenbot/tests/test_slippage_variants.py >/dev/null
echo "krakenbot slippage variants: ok"
