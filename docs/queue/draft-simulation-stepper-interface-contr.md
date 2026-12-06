# Draft Simulation Stepper Interface Contr

<!-- drafted by the CIOS dev queue (job #1526, model tier mid); merged on green CI, reported -->
## Draft simulation-stepper interface contract for CIOS engineering apps

The simulation stepper provides a deterministic, single-threaded advance function for discrete-time physics and EDA kernels. The contract specifies three entry points: step_init allocates and zeroes a context given a model descriptor; step_advance advances the context by one logical tick and returns a status code; step_fini releases all resources. The context is opaque to callers and contains only plain-old-data fields so it can be snapshotted, migrated, or replayed without serialization logic.

Time is represented as a 64-bit unsigned tick count. The model descriptor supplies fixed parameters such as grid dimensions, material tables, and boundary conditions. step_advance must be pure with respect to the context and descriptor; it may not perform I/O, allocate memory, or invoke callbacks. Determinism is required: identical inputs produce identical outputs across architectures and compiler versions.

Error codes are non-negative integers. Zero indicates success. Positive values encode domain-specific conditions such as convergence reached, stability limit exceeded, or boundary violation. The caller decides whether to continue, roll back, or abort.

The interface is header-only and freestanding. It uses only stdint.h and stddef.h. No kernel services, locks, or floating-point environment assumptions are made. Implementations may use fixed-point arithmetic or soft-float; the contract does not mandate IEEE-754 compliance.

This contract is a paper specification. No binary artifacts, mainnet deployment, or secret material are involved.
