#!/bin/sh
# Job #2548: Skynet numerics edge-case tests.
set -eu
cd "$(dirname "$0")/../lang/skynet"
python3 -m pytest -q -p no:cacheprovider tests/test_numerics_edge.py >/dev/null
echo "skynet numerics edge: ok"
