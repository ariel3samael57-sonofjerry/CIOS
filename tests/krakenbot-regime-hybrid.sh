#!/bin/sh
# Jobs #4741/#5455: paper regime-switched breakout / mean-reversion hybrid tests.
set -eu
cd "$(dirname "$0")/.."
python3 -m pytest -q -p no:cacheprovider krakenbot/tests/test_regime_hybrid.py >/dev/null
echo "krakenbot regime hybrid: ok"
