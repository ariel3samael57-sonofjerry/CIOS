#!/bin/sh
# Job #5750: paper daily-loss-limit Monte-Carlo tests.
set -eu
cd "$(dirname "$0")/.."
python3 -m pytest -q -p no:cacheprovider krakenbot/tests/test_daily_loss_mc.py >/dev/null
echo "krakenbot daily loss mc: ok"
