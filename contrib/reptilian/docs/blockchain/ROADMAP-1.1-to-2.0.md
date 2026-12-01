# Reptilian Blockchain / Web3 / Web4 Roadmap

| Release | Scope | Exit criteria |
|---|---|---|
| 1.1 | Cryptographic primitives | Known hash vectors, signature and Merkle tests |
| 1.2 | Blockchain primitives | Canonical transaction/block/receipt encoding and validation |
| 1.3 | Deterministic VM | Versioned bytecode, verifier, gas metering, isolated state and rollback prototype |
| 1.4 | Contract language | Experimental DSL compiler to RVM1, ABI metadata, state initialization, in-instance state, events, public/private dispatch (no caller auth yet) |
| 1.5 | Local chain | State transition, mempool, block production, JSON-RPC |
| 1.6 | Distributed chain | Peer protocol, consensus implementation, finality and adversarial tests |
| 1.7 | Web3 SDK | Wallet interface, RPC client, generated bindings, subscriptions |
| 1.8 | Developer framework | Project scaffolding, test harness, debugger, deployment workflow |
| 1.9 | Interoperability | Explicit bridge model, light-client proofs, replay protection |
| 2.0 | Web4 agent economy | Agent identities, capability grants, spend limits, verifiable action receipts |

Every release must preserve the original Reptilian interpreter, Cranelift backend,
agent runtime, LSP, and freestanding/kernel capabilities. Blockchain execution
must use a separate deterministic VM; never execute untrusted contracts through
the general-purpose interpreter or native backend.

A release is not production-ready merely because it compiles. Require reproducible
builds, deterministic cross-node test vectors, fuzzing, resource-limit tests,
security review, and documented upgrade/migration behavior.


## 1.5 — Local Blockchain (prototype)
- Added `rept-node`: local account ledger, signed-transfer mempool, block production, receipt roots, deterministic account state root, snapshot persistence, and loopback JSON-RPC.
- Single-node only; no consensus or P2P. Contract execution is not yet integrated into node transactions.


## 1.6.0 — Peer networking foundation
Adds `rept-p2p` signed peer identity handshakes, bounded transport framing and in-memory peer book. Encrypted QUIC/TLS transport, discovery, synchronization and consensus remain future work. See `1.6.0-peer-networking.md`.
