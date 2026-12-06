#!/bin/sh
# Job #2384: SEAL std/linalg exact matrix inverse (interpreter backend).
set -eu
ROOT=$(cd "$(dirname "$0")/.." && pwd)
cd "$ROOT/contrib/seal"
python3 sealc.py check tests/test_linalg.seal >/dev/null
out=$(python3 sealc.py run tests/test_linalg.seal)
[ "$out" = "linalg ok" ] || { echo "unexpected: $out"; exit 1; }
python3 -m pytest -q -p no:cacheprovider tests/test_linalg_property.py >/dev/null
echo "seal linalg: ok"
