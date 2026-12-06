# Draft Linear Algebra Matrix Ops Spec For

<!-- drafted by the CIOS dev queue (job #2297, model tier mid); merged on green CI, reported -->
## Draft linear-algebra matrix ops spec for Skynet kernel

Current CIOS kernel sources contain no matrix or linear-algebra primitives. Files such as kernel/evolve.c at 590 lines, kernel/learn.c at 165 lines, kernel/cc.c at 479 lines, and kernel/shell.c at 1399 lines provide compiler, evolution, and command facilities yet offer no vector or matrix types. Kernel/heap.c at 151 lines and kernel/slab.c at 32 lines manage memory but expose only scalar allocation. Kernel/vmm.c at 401 lines and kernel/pmm.c at 150 lines handle paging and frames without dense array support. This absence creates a capability gap for future EDA tooling that would require matrix multiplication, inversion, and decomposition routines. Any addition must remain within freestanding C11 constraints used across kernel/*.c sources. Paper or testnet evaluation only is permitted. The gap report identifies the need for new portable matrix operations that integrate with existing buffer cache, virtual file system, and scheduler components without altering verified paths.
