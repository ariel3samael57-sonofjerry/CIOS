# Cios Os Define M3 System Call Abi Spec

<!-- drafted by the CIOS dev queue (job #785, model tier mid); merged on green CI, reported -->
## CIOS OS: Define M3 System Call ABI Spec

The CIOS OS defines a simple and efficient system call ABI (Application Binary Interface) for interaction between userland applications and the kernel. This ensures compatibility and reliability across different components of the system.

System calls in CIOS are invoked using a specific instruction (`syscall`) followed by an identifier indicating the type of operation. Each system call takes parameters via registers and returns results through designated registers. This design minimizes overhead and enhances performance.

For example, a `read` system call might use the following register layout:
- R0: syscall number (e.g., 1 for read)
- R1: file descriptor
- R2: buffer address
- R3: buffer size
- R4: return value (number of bytes read)

Upon execution, the kernel checks the validity of the parameters, performs the requested operation, and sets the appropriate return values in the specified registers. This process is handled internally by the kernel's scheduler, ensuring that system calls are executed efficiently and safely.

This ABI specification allows developers to write portable and reliable userland applications, leveraging the full capabilities of the CIOS OS without needing to understand internal kernel mechanisms.
