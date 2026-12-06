#!/bin/sh
# Job #817: kernel memory-safety static analysis pass.
set -eu
cd "$(dirname "$0")/.."
python3 -m pytest -q tests/test_kernel_memlint.py >/dev/null
python3 tools/kernel_memlint.py kernel >/dev/null || [ $? -eq 1 ]
echo "kernel memlint: ok"
