#!/bin/sh
# Job #5345: paper krakenbot R-multiple tracker tests.
set -eu
cd "$(dirname "$0")/.."
python3 -m pytest -q -p no:cacheprovider krakenbot/tests/test_r_multiple.py >/dev/null
echo "krakenbot r-multiple: ok"
