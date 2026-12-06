#!/bin/sh
# Job #2578: walk-forward mean-reversion paper harness tests (offline, synthetic).
set -eu
cd "$(dirname "$0")/.."
python3 -m pytest -q -p no:cacheprovider krakenbot/tests/test_meanrev_harness.py >/dev/null
echo "kbot meanrev harness: ok"
