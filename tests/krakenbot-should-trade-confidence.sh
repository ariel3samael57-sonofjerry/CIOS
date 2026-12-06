#!/bin/sh
# Fix: krakenbot should_trade() confidence floor (repo copy, paper only).
set -eu
cd "$(dirname "$0")/.."
python3 -m pytest -q -p no:cacheprovider tests/test_krakenbot_should_trade_confidence.py tests/test_krakenbot_et_gate.py >/dev/null
echo "krakenbot should_trade confidence: ok"
