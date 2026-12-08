#!/bin/sh
# Jobs #5479/#4920/#6224: paper execution latency impact tests.
set -eu
cd "$(dirname "$0")/.."
python3 -m pytest -q -p no:cacheprovider krakenbot/tests/test_execution_latency.py >/dev/null
echo "krakenbot execution latency: ok"
