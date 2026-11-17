# Security

<!-- drafted by the CIOS dev queue (job #198, model tier mid); needs human review -->
## Permission model

CIOS implements a minimal, static permission model suitable for its embedded and educational scope. The system does not employ traditional Unix-style user IDs, group IDs, or complex access control lists. Instead, security boundaries are defined by the separation between kernel space and user space, enforced by the Memory Management Unit and the exception handling mechanisms in `kernel/except.c` and `kernel/idt.c`.

File permissions are managed through the Virtual File System layer in `kernel/vfs.c`. The VFS abstracts the underlying storage drivers, such as `kernel/diskfs.c` for the AIFS image file system and `kernel/nvme.c` for direct block access. Access to file descriptors is governed by the file descriptor table in `kernel/fd.c`, which tracks open files and their associated permissions. The shell in `kernel/shell.c` and `kernel/shell_port.c` mediates user requests, ensuring that operations like read, write, and execute are validated against the current process context.

The kernel maintains a simple state for accessibility features in `kernel/a11y.c`, but this does not influence security permissions. Network access is controlled by the socket layer in `kernel/socket.c`, which restricts binding and connection attempts based on the configured network interfaces in `kernel/netcfg.c`. There is no dynamic privilege escalation mechanism; all privileged operations must be explicitly invoked through system calls defined in `kernel/syscall.c`. The absence of a multi-user login system means that all processes run with the same base privileges unless explicitly restricted by the VFS or socket layers. This design prioritizes simplicity and predictability over granular access control, aligning with the CIOS goal of providing a transparent and auditable operating system environment.
