#!/bin/sh
# Job #2586: local-VM (in-process py-evm) Solidity deployment harness.
# Skips (exit 0 with SKIP) when the local-EVM venv or solc is absent.
set -u
ROOT=$(cd "$(dirname "$0")/.." && pwd)
PY=${LOCAL_EVM_PY:-$HOME/cios/opt/local-evm/venv/bin/python}
H="$ROOT/scripts/sc_localvm_harness.py"
S="$ROOT/tests/sc-localvm/erc20_golden.json"
G="$ROOT/parity/erc20/golden"
[ -x "$PY" ] || { echo "sc localvm: SKIP (no local-EVM venv at $PY)"; exit 0; }

"$PY" "$H" "$G/skynet.sol" "$G/ailang.sol" "$G/reptilian.sol" --scenario "$S"
rc=$?
[ $rc -eq 77 ] && { echo "sc localvm: SKIP (solc missing)"; exit 0; }
[ $rc -eq 0 ] || { echo "sc localvm: golden ERC-20 scenario failed rc=$rc"; exit 1; }

# A wrong expectation must fail (rc 1), not pass silently.
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
sed 's/"expect": 850/"expect": 851/' "$S" > "$T/bad.json"
"$PY" "$H" "$G/skynet.sol" --scenario "$T/bad.json" > "$T/out" 2>&1
[ $? -eq 1 ] && grep -q "got 850, expected 851" "$T/out" || { echo "negative check did not fail"; cat "$T/out"; exit 1; }

# A missing expected revert must fail too.
printf '%s\n' '{"constructor":["T","T",5],"steps":[{"tx":"transfer","args":["$1",1],"expect_revert":"InsufficientBalance"}]}' > "$T/norev.json"
"$PY" "$H" "$G/skynet.sol" --scenario "$T/norev.json" > "$T/out" 2>&1
[ $? -eq 1 ] && grep -q "expected revert InsufficientBalance" "$T/out" || { echo "missing-revert check did not fail"; cat "$T/out"; exit 1; }

# Unknown step keys are a usage error (rc 2).
printf '%s\n' '{"constructor":["T","T",5],"steps":[{"tx":"transfer","value":1}]}' > "$T/key.json"
"$PY" "$H" "$G/skynet.sol" --scenario "$T/key.json" > /dev/null 2>&1; r=$?
[ $r -eq 1 ] || [ $r -eq 2 ] || { echo "unknown key not rejected rc=$r"; exit 1; }

echo "sc localvm: ok"
