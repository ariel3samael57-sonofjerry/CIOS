#!/bin/sh
# Job #2564: stochastic oscillator evolve-fitness tests (offline, synthetic OHLC).
set -eu
cd "$(dirname "$0")/.."
python3 -m pytest -q -p no:cacheprovider krakenbot/tests/test_stoch_fitness.py >/dev/null
echo "kbot stoch fitness: ok"
