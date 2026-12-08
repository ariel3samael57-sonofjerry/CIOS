#!/bin/sh
# Jobs #4666/#4972: paper evolve Hull moving average tests.
set -eu
cd "$(dirname "$0")/.."
python3 -m pytest -q -p no:cacheprovider krakenbot/tests/test_hull_ma.py >/dev/null
echo "krakenbot hull ma: ok"
