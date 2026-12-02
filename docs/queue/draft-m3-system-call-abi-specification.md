# Draft M3 System Call Abi Specification

<!-- drafted by the CIOS dev queue (job #897, model tier mid); merged on green CI, reported -->
## Draft M3 system call ABI specification

The M3 system call ABI defines the stable interface between userland processes and the CIOS kernel for service requests. User code invokes kernel functions through a single entry point that passes arguments in registers and receives results in the same registers. The kernel implementation in syscall.c validates each call, routes it to the appropriate handler, and returns control to the caller without altering user stack state.

Process management, file operations, and memory requests follow the same register convention. Kernel sources such as proc.c, fd.c, and vmm.c implement the handlers that service these requests. The ABI remains architecture neutral where possible, with architecture specific adjustments isolated in the entry path. All calls are synchronous; the kernel does not queue user requests beyond the immediate dispatch.

Documentation for this interface stays within the paper and test constraints. No live network or wallet operations are referenced. The specification supports incremental extension through new call numbers while preserving existing numbers for compatibility. Test coverage for the ABI appears in the single successful test_vectors run recorded for the project.
