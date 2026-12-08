#!/bin/sh
# Jobs #5403/#2537: paper evolve Parabolic SAR tests.
set -eu
cd "$(dirname "$0")/.."
python3 -m pytest -q -p no:cacheprovider krakenbot/tests/test_parabolic_sar.py >/dev/null
echo "krakenbot parabolic sar: ok"
