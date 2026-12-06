#!/bin/sh
# Job #2733: paper evolve Calmar / Omega metrics unit tests.
set -eu
cd "$(dirname "$0")/.."
python3 -m pytest -q -p no:cacheprovider krakenbot/tests/test_evolve_metrics.py >/dev/null
echo "krakenbot evolve metrics: ok"
