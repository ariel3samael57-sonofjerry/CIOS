# Reptilian sandboxed egress proof — executed run

Verdict: PASS

Job: #3564 (supersedes #3488/PR #2986 false-done report-only claim). Base main: `e7924335583b5b3cc6106eef12560a57e68b4957`.

Sandbox: scratch directory on Ubuntu; `unshare -n` network namespace; `env -i` with minimal PATH/HOME inside scratch; offline vendored cargo build (`cargo test --frozen --workspace`); loopback only; no keys, secrets, wallets, or live paths touched; node process killed after the run.

## Decisive lines

Build/test (`build.log`):

```text
EGRESS_PROOF_BUILD_EXIT=0
EGRESS_PROOF_TESTS_PASSED=206
EGRESS_PROOF_TESTS_FAILED=0
test result: ok. 5 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.19s
```

Egress probe (`egress-probe.log`): executed TCP connect attempt to `1.1.1.1:443` inside the network namespace.

```text
EGRESS_PROBE_TARGET=1.1.1.1:443
EGRESS_PROBE_ERRNO=101
EGRESS_PROBE_ERRNO_NAME=ENETUNREACH
EGRESS_PROBE_ERROR=[Errno 101] Network is unreachable
EGRESS_PROBE_RESULT=BLOCKED
```

Listener evidence (`ss.log`): `ss -tlnp` inside the sandbox showed the node only on loopback while running, and no node listener after shutdown.

```text
LISTEN 0      128        127.0.0.1:18545      0.0.0.0:*    users:(("rept-node",pid=3650698,fd=3))
```

Node round-trip (`node.log`): `rept-node` started in the sandbox, bound `127.0.0.1:18545`, answered JSON-RPC status/balance/block requests, and shut down cleanly.

```text
RPC rept_status RESPONSE={"id": 1, "jsonrpc": "2.0", "result": {"accounts": 1, "chain_id": 1337, "height": 0, "mempool_len": 0, "state_root": "0c24f9adb3ad2df22de9094ea8818e8c74f8ac3b1390e81bb4fa6b5fe5cd4e6d"}}
RPC rept_getBalance RESPONSE={"id": 2, "jsonrpc": "2.0", "result": {"balance": 1000000, "nonce": 0}}
RPC_ROUNDTRIP_RESULT=PASS
NODE_SHUTDOWN=clean
```

## Artifacts

- `build.log` — raw vendored offline cargo test/build output with exit and test-count summary.
- `egress-probe.log` — raw public-IP connect attempt and failure.
- `ss.log` — raw `ss -tlnp` before node, while node running, and after shutdown.
- `node.log` — raw node status/genesis/RPC/shutdown output.

## Pre-merge gate

`tools/check_reptilian_egress_artifacts.py` is wired into CI as `reptilian_egress_artifact_gate`. A PR touching this directory must include `build.log`, `egress-probe.log`, and `ss.log` in the same diff with decisive PASS lines; a report-only diff fails the gate.
