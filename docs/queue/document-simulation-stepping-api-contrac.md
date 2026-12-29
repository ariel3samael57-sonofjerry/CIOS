# Document Simulation Stepping Api Contrac

<!-- drafted by the CIOS dev queue (job #17388, model tier mid); merged on green CI, reported -->
## [requeue #8521] Document simulation stepping API contract for Skynet

This section records the paper-only simulation stepping API contract used by Skynet components inside CIOS version 0.99.0. The contract defines deterministic step execution for kernel-level simulation loops that operate on fixed test vectors and backtest data. All calls remain inside freestanding C11 sources under kernel/ and accept only in-memory buffers. No network, wallet, or live order paths are present.

The API requires an explicit step count, a read-only input array, and an output buffer sized at allocation time. Each step must update internal state without side effects on hardware timers or device registers. Callers supply a failure-class enum so that simulation runs can terminate early on detected budget or correlation violations. Return values report completion status and any regime-switch flags encountered during the run.

Implementation must reside in the target source file with executable logic rather than comments or placeholders. Existing unit tests exercise the stepping path and must fail when the contract logic is removed. CI runs on the host gate enforce green status before any merge. All activity stays restricted to testnet or paper datasets. Evidence consists of test logs plus the exact diff that introduced the contract checks.
