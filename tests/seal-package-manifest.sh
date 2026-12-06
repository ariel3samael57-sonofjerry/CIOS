#!/bin/sh
# Host test: SEAL package manager manifest skeleton (job #2037).
set -e
cd "$(dirname "$0")/../contrib/seal"
python3 -m pytest -q -p no:cacheprovider tests/test_package_manifest.py 2>&1 | tail -1
python3 -m pytest -q -p no:cacheprovider tests/test_package_manifest.py >/dev/null 2>&1
echo "seal package manifest: ok"
