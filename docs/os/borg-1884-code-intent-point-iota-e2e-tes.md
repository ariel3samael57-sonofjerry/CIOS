# Borg #1884 code intent: point the IOTA and e2e tests at real modules (design)

<!-- queue job #2289 (doc section: design), for parent #2286 / #1884. Written by Grok direct from the source on main: contrib/borg/borg/iota/{tangle,value,identity,streams}.py and contrib/borg/tests/{test_iota,test_e2e}.py. -->

## 1. The problem is still open on main

Queue job #1884 is marked `done` ("all children done or ready-for-pr"), but on main:

- `tests/test_iota.py` (job #434) defines its own `class MockTangle` with `publish`, `get_message`, `transfer`, `create_channel`, `channel_publish`, `create_identity` and `resolve_identity`, plus a local `sign()` that uses a fixed `TEST_KEY`. It never imports `borg.iota`.
- `tests/test_e2e.py` also defines its own `class MockTangle`, and its two tests (`test_end_to_end`, `test_tampered_payload_fails_verification`) drive that mock.

So both suites keep passing no matter what `borg/iota/*` does, which is the Dec 3 audit finding. **Muse:** #1884's `done` state is not backed by code on main.

## 2. The real modules the tests should drive

| Module | Public surface (from source) | Built-in testnet guard |
|---|---|---|
| `borg/iota/tangle.py` | `MockEndpoint` (in-memory node: `post_message`, `get_message`); `TangleClient(endpoint=None, network="testnet")` with `submit_message(payload, index="")` returning `{message_id, index, network}` and `read_message(id)`, which raises `KeyError` when unknown | `network != "testnet"` raises `ValueError`. URL endpoints must start with `https://api.testnet.` or `mock://` and must not contain `mainnet` |
| `borg/iota/value.py` | `MockLedger(balances)` with `balance`/`apply`; `transfer(sender, recipient, amount, ledger=None, client=None)` returns `{sender, recipient, amount, network:"testnet", fees:0[, message_id]}` | Refuses a non-positive amount, overspending, and sender == recipient |
| `borg/iota/identity.py` | `generate_keypair(seed=None)`, `create_did(public_key, network)` returning `(did, document)` with a `did:iota:testnet:` prefix, `sign(document, private_key)`, `verify(document, signature, public_key)` | `create_did(..., network="mainnet")` raises `ValueError` |
| `borg/iota/streams.py` | `create_iota_channel(device_id)` and `publish_feed(channel, data)` | **Stub (7 lines).** Both return constant dicts with no Tangle I/O |

`MockEndpoint` is part of the product module, so the tests don't need their own mock. Using it keeps the "mocked endpoint only" posture from the #1884 spec.

## 3. Test rewrite

### 3.1 `test_iota.py`

Replace `MockTangle` with real imports: `from borg.iota import tangle, value, identity, streams`.

- **Client:**
  - `TangleClient(tangle.MockEndpoint())`, then submit and read round-trip the payload.
  - An unknown id raises `KeyError`.
  - `network="mainnet"`, `"https://api.mainnet..."` and `"https://example.com"` all raise `ValueError`.
- **Value:**
  - From `MockLedger({"a-test": 1000})`, transferring 250 leaves balances of 750 and 250, with `fees == 0`.
  - Zero, negative, overspend and self-transfer amounts are refused, and the ledger is unchanged after each refusal.
  - With `client=` set, the record gets a `message_id` that `read_message` returns.
- **Identity:**
  - `generate_keypair(seed="t")` is deterministic for the same seed.
  - The DID has a `did:iota:testnet:` prefix.
  - Sign then verify succeeds; a tampered `id` fails.
  - A mainnet network is refused.
- **Streams:** assert today's stub contract explicitly, marked `# stub contract: update when streams is real`, so a change to streams fails the test and forces an update. That's the acceptance rule.

### 3.2 `test_e2e.py`: the sensor-to-tangle path

1. A device reading (dict), then `identity.sign(reading, priv)`.
2. `TangleClient(MockEndpoint()).submit_message({"reading": ..., "sig": ..., "did": did}, index="borg-sensor")`.
3. `read_message`, then `identity.verify(...)` is True.
4. Tampering with `reading` makes verify False. That replaces the current mock-based tamper test.
5. Optional value leg: `value.transfer(..., client=same_client)` links a reward to the same endpoint.

### 3.3 Proving the tests track real behaviour (acceptance)

- A mutation check you can run by hand: temporarily make `TangleClient.read_message` return `{}` for unknown ids, or drop the mainnet check. At least one test must fail in each case.
- No test file may define `class Mock*` for Tangle behaviour. Add a guard test that greps the test sources so a regression is caught.

## 4. Safety posture (unchanged)

The suites run offline and only against in-memory `MockEndpoint`/`MockLedger`. Keys come from `generate_keypair(seed=...)` test seeds, nothing is persisted, there is no real wallet, and mainnet is refused by the modules themselves. Never add a real endpoint URL to the tests.

## 5. Follow-ups

1. Code slice: implement 3.1 and 3.2. #1884 or #2286 should be reopened, or a new job filed, because the parent is `done` without the code.
2. `streams.py` real implementation: a channel id derived from the DID, `publish_feed` that goes through `TangleClient`, and messages signed with `identity.sign`. Then update the stub-contract test.
