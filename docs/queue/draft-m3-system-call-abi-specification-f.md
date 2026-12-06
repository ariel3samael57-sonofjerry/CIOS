# Draft M3 System Call Abi Specification F

<!-- drafted by the CIOS dev queue (job #861, model tier mid); merged on green CI, reported -->
## Draft M3 System Call ABI Specification for Skynet

The Draft M3 System Call Application Binary Interface (ABI) specification outlines the interface between user-space applications and the CIOS kernel. This document is intended for use during paper or testnet phases, ensuring compatibility and reliability without involving any real-world transactions.

### Syscall Numbers

Each system call is identified by a unique number, which is used by user-space programs to invoke specific kernel services. Below are some example syscall numbers:

- `SYS_read`: Read data from a file descriptor.
- `SYS_write`: Write data to a file descriptor.
- `SYS_open`: Open a file.
- `SYS_close`: Close a file.
- `SYS_execve`: Execute a new program.

### Argument Passing Conventions

Arguments for system calls are passed via registers. The first six arguments (`arg0` through `arg5`) are passed using the RDI, RSI, RDX, RCX, R8, and R9 registers respectively. Additional arguments can be passed on the stack.

For example, the `SYS_read` system call might be invoked as follows:


int read(int fd, void *buf, size_t count);


In assembly, this would translate to:


mov rdi, fd          ; File descriptor
mov rsi, buf         ; Buffer address
mov rdx, count       ; Number of bytes to read
syscall              ; Invoke SYS_read


This specification ensures that all user-space applications adhere to a consistent interface, facilitating development and maintenance across different components of the Skynet ecosystem.
