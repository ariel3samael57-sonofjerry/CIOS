#!/bin/sh
# Job #2583: Skynet simulation stepper harness example + checks.
set -eu
cd "$(dirname "$0")/../lang/skynet"
python3 -m pytest -q -p no:cacheprovider tests/test_sim_stepper.py tests/test_examples.py >/dev/null
echo "skynet sim stepper: ok"
