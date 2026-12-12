#!/bin/sh
# Job #2535: paper krakenbot research candidate flag exclusion tests.
set -eu
cd "$(dirname "$0")/.."
python3 -m pytest -q -p no:cacheprovider krakenbot/tests/test_research_candidates.py >/dev/null
echo "kbot research candidates: ok"
