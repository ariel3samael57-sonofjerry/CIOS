#!/bin/sh
# Job #3959: forex Fibonacci signals verification (look-ahead, determinism, accounting).
set -eu
cd "$(dirname "$0")/.."
python3 -m pytest -q -p no:cacheprovider tests/test_forex_fib_verification.py >/dev/null
echo "forex fib verification: ok"
