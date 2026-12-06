# Cios Os Write System Call Calling Conven

<!-- drafted by the CIOS dev queue (job #919, model tier mid); merged on green CI, reported -->
## CIOS OS: Write System Call Calling Convention Specification for M3

The CIOS OS kernel uses a specific calling convention for system calls on the M3 architecture. This ensures consistency and efficiency across all system calls.

### Register Usage

- **R0**: Stores the system call number.
- **R1-R3**: Used as general-purpose registers for passing arguments to the system call.
- **R4**: Returns the result of the system call if successful.
- **R5**: Contains an error code if the system call fails.

### Error Code Mapping

Error codes are standardized to facilitate debugging and error handling in userland applications. Common error codes include:

- `EOK`: Operation completed successfully.
- `EINVAL`: Invalid argument provided.
- `ENOENT`: File or directory does not exist.
- `ENOMEM`: Insufficient memory available.
- `EBUSY`: Resource is busy.
- `EACCES`: Permission denied.
- `ENOTTY`: Inappropriate ioctl for device.

These error codes are mapped to specific values within the system call interface, ensuring that userland applications can easily interpret the outcome of system calls.

This document serves as a reference for developers implementing system calls in userland applications, ensuring compatibility and reliability with the CIOS OS kernel.
