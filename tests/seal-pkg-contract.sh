#!/bin/sh
# Job #2193: check the documented `sealc pkg` contract against the real CLI.
set -eu
ROOT=$(cd "$(dirname "$0")/.." && pwd)
SEALC="python3 $ROOT/contrib/seal/sealc.py"
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
mkdir -p "$T/lib" "$T/app"
$SEALC pkg init -C "$T/lib" --name lib >/dev/null
$SEALC pkg init -C "$T/app" --name app >/dev/null
out=$($SEALC pkg add ../lib -C "$T/app"); [ "$out" = "OK: added dep ../lib" ]
$SEALC pkg add ../lib -C "$T/app" >/dev/null   # idempotent
[ "$(grep -c '^deps' "$T/app/Seal.toml")" = 1 ]
grep -q "^deps = \['../lib'\]$" "$T/app/Seal.toml"
$SEALC pkg lock -C "$T/app" | grep -q "^OK: wrote "
python3 - "$T/app/Seal.lock" <<'PY'
import json, sys
d = json.load(open(sys.argv[1]))
assert d == {"name": "app", "version": d["version"], "deps": ["../lib"]}, d
assert open(sys.argv[1]).read().endswith("\n")
PY
$SEALC pkg status -C "$T/app" | grep -q "^deps: \['../lib'\]"
if $SEALC pkg status -C "$T" >/dev/null 2>&1; then echo "expected failure without Seal.toml"; exit 1; fi
echo "seal pkg contract: ok"
