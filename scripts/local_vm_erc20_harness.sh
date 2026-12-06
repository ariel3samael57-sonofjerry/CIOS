#!/bin/sh
# local-VM only ERC-20 harness (paper/testnet only; no node, no keys, no RPC).
# Was an echo-only stub (#2466); now runs the real in-process py-evm harness
# from job #2586 against the three golden parity ERC-20 contracts.
set -e
ROOT=$(cd "$(dirname "$0")/.." && pwd)
exec sh "$ROOT/tests/sc-localvm.sh"
