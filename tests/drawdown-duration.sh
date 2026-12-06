#!/bin/sh
# Host test: paper krakenbot max drawdown duration metric + report wiring (job #2557).
set -e
cd "$(dirname "$0")/.."
python3 -m unittest -q krakenbot/tests/test_drawdown_duration.py 2>&1 | tail -3
python3 -m unittest krakenbot/tests/test_drawdown_duration.py >/dev/null 2>&1
echo "drawdown duration: ok"
