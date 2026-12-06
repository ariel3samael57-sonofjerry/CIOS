#!/bin/sh
# Job #2552 slice 1: Skynet C backend native fs.exists (checker + codegen +
# harness hook + interpreter cross-check), plus the full codegen/checker suites.
set -eu
cd "$(dirname "$0")/../lang/skynet"
python3 -m pytest -q -p no:cacheprovider tests/test_codegen.py tests/test_checker.py tests/test_stdlib_fs.py >/dev/null
echo "skynet codegen fs.exists slice: ok"
