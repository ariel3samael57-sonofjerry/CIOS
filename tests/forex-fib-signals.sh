#!/bin/sh
# Job #3958: forex Fibonacci signal family unit tests (paper only).
set -eu
cd "$(dirname "$0")/.."
python3 -m pytest -q -p no:cacheprovider tests/test_forex_fib_signals.py >/dev/null
echo "forex fib signals: ok"
