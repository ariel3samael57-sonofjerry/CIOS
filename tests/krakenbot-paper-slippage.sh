#!/bin/sh
# Job #2731: paper krakenbot slippage model unit tests.
set -eu
cd "$(dirname "$0")/.."
python3 -m pytest -q -p no:cacheprovider krakenbot/tests/test_paper_slippage.py >/dev/null
echo "krakenbot paper slippage: ok"
