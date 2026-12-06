# Cios Os Draft M3 System Call Abi Specifi

<!-- drafted by the CIOS dev queue (job #768, model tier tiny); merged on green CI, reported -->
## CIOS OS: Draft M3 system call ABI specification

The CIOS kernel provides a minimal system call interface for user mode tasks running on x86-64 and compatible platforms. Calls are issued through a single entry point that accepts a numeric identifier in the first argument register followed by up to five additional parameters. Return values occupy the same register used for the identifier on entry, with negative values indicating failure. 

Basic calls cover process control, memory mapping, file descriptor operations, and console output. Error codes follow a compact set of constants that map directly to kernel status values already present in the exception and process modules. All calls are synchronous and do not block the scheduler beyond the time required for the requested action. 

The interface remains stable across kernel versions 0.99.0 and later. Implementations must preserve register state for the caller except for the return register and any flags modified by the underlying CPU instructions. Documentation for each call lists its identifier, parameter layout, and the exact error codes it may produce. No additional metadata or variable-length structures are passed through the ABI.
