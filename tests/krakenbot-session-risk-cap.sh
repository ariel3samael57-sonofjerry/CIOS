#!/bin/sh
# Job #4649: paper krakenbot session-based risk cap simulator unit tests.
set -eu
cd "$(dirname "$0")/.."
python3 -m pytest -q -p no:cacheprovider krakenbot/tests/test_session_risk_cap.py >/dev/null
echo "krakenbot session risk cap: ok"
