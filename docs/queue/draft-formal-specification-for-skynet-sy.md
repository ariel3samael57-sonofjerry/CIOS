# Draft Formal Specification For Skynet Sy

<!-- drafted by the CIOS dev queue (job #700, model tier mid); merged on green CI, reported -->
## Draft Formal Specification for Skynet System-call ABI (M1)

The Skynet system-call Application Binary Interface (ABI) defines the interface between user-space applications and the CIOS kernel. This document outlines the register and stack conventions for system calls, ensuring compatibility and predictability across different hardware architectures.

### Register Conventions

- **RAX**: Used as the syscall number.
- **RBX**: Used as the first argument.
- **RCX**: Used as the second argument.
- **RDX**: Used as the third argument.
- **RSI**: Used as the fourth argument.
- **RDI**: Used as the fifth argument.
- **R8** - **R11**: Used as additional arguments if needed.

### Stack Convention

- The stack is used for passing arguments beyond the first six registers.
- Arguments are pushed onto the stack in reverse order, i.e., the last argument is pushed first.
- The stack pointer (RSP) points to the top of the stack.

### Return Value

- The return value is stored in RAX upon successful execution of a system call.
- In case of an error, RAX contains a negative error code.

### Error Handling

- Errors are indicated by returning a negative value in RAX.
- Common errors include EPERM (Operation not permitted), ENOENT (No such file or directory), and EACCES (Permission denied).

This draft provides a foundational framework for implementing system calls in the Skynet environment, ensuring a consistent and predictable interface for developers working within the CIOS ecosystem. Future revisions may introduce more complex data types and error handling mechanisms as the system evolves.
