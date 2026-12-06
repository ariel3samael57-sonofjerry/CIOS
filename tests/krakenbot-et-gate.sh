#!/bin/sh
# Job #2013: krakenbot ET-hour regime gate (paper only).
set -eu
cd "$(dirname "$0")/.."
python3 -m py_compile krakenbot/decision.py
python3 -m pytest -q tests/test_krakenbot_et_gate.py >/dev/null
echo "krakenbot et gate: ok"
