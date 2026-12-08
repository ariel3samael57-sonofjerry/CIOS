#!/bin/sh
# Jobs #6063/#6065/#6168/#4785: paper GA operators tests.
set -eu
cd "$(dirname "$0")/.."
python3 -m pytest -q -p no:cacheprovider krakenbot/tests/test_ga_operators.py >/dev/null
echo "krakenbot ga operators: ok"
