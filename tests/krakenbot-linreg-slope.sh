#!/bin/sh
# Jobs #4661/#5130: paper evolve linear-regression slope indicator tests.
set -eu
cd "$(dirname "$0")/.."
python3 -m pytest -q -p no:cacheprovider krakenbot/tests/test_linreg_slope.py >/dev/null
echo "krakenbot linreg slope: ok"
