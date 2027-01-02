# Write Design Note On Linear Types For Fu

<!-- drafted by the CIOS dev queue (job #5616, model tier mid); merged on green CI, reported -->
## Design Note on Linear Types for Future SC Contracts

Linear types enforce single-use semantics for resources, preventing accidental duplication or loss in smart-contract execution. In the CIOS testnet environment they can be modelled as compile-time annotations that the kernel's bytecode verifier checks before allowing a transaction to commit. The verifier tracks ownership flow across function calls, ensuring that a linear value is either consumed, transferred, or explicitly dropped. When a contract creates a token, the token's identifier is marked linear; any subsequent operation must either move the identifier to another contract or destroy it, otherwise the verifier rejects the bytecode.

To integrate linear types without affecting existing freestanding C11 modules, we introduce a lightweight metadata table in the kernel's `kernel/bytecode_syscall.c` layer. Each entry records the current owner and a usage flag. The table is updated atomically during syscall dispatch, leveraging the existing lock-free primitives in `kernel/heap.c`. Because the design is paper-only, all tests run on the testnet sandbox, using mock wallets and deterministic RNG seeds. No real keys or mainnet interactions are required, satisfying the CIOS policy of safe, non-live development. This approach provides a clear path to future formal verification of resource safety while keeping the kernel footprint minimal.
