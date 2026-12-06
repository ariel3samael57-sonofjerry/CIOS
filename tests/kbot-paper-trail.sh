#!/bin/sh
# Job #909: paper krakenbot widened trailing stop tests.
set -eu
cd "$(dirname "$0")/.."
python3 -m pytest -q -p no:cacheprovider krakenbot/tests/test_paper_policy_trail.py >/dev/null
echo "kbot paper trail: ok"
