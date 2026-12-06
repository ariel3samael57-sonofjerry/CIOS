#!/bin/sh
# Job #2625: Skynet fixed-point sqrt + precision harness.
set -eu
cd "$(dirname "$0")/../lang/skynet"
python3 -m pytest -q tests/test_stdlib_fixed.py >/dev/null
echo "skynet fixed sqrt: ok"
