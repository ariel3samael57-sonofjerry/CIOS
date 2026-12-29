# Cios Languages Wasm Target

<!-- drafted by the CIOS dev queue (job #15737, model tier mid); merged on green CI, reported -->
## Design

CIOS version 0.99.0 provides a freestanding C11 kernel base that supports language targets through its compiler and execution paths. The WASM target extends this base by mapping kernel primitives such as memory management, system calls, and device interfaces to WebAssembly modules. Kernel sources in kernel/ supply the required building blocks, including heap allocation, virtual memory structures, and process scheduling. These components allow a minimal C subset compiler to emit WASM bytecode that runs under the same safety and resource limits enforced for native code. The design keeps all execution paper-only and testnet scoped, with no live network or wallet interactions. Validation occurs through existing test vectors that exercise walk-forward sessions and fitness calculations. Changes remain additive and must pass CI checks before merge. This approach reuses the established call graph export and journal logging facilities to maintain traceability across native and WASM paths.
