# Security boundaries for blockchain development

The current distributed-agent protocol is not a blockchain protocol. It uses
length-prefixed JSON over TCP and must not be exposed to untrusted clients as a
contract execution environment. It has no consensus, authenticated peer
identity, encrypted transport, or contract sandbox.

The Cranelift backend supports only a subset of the language and is not a
consensus VM. The existing agent runtime uses operating-system threads and is
not deterministic. Contract execution must be isolated in a new deterministic
VM with an explicit host-call allowlist and resource meter.

Cryptographic primitives in `rept-crypto` are implementation building blocks,
not a security audit. Production use requires dependency review, side-channel
review, key-custody design, fuzzing, differential tests, and external audit.
