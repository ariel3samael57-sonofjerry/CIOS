# Musl

<!-- drafted by the CIOS dev queue (job #169, model tier mid); needs human review -->
## musl port plan

The CIOS kernel currently relies on freestanding C11 semantics, meaning it lacks a standard C library. To support higher-level applications and simplify development, the project plans to port musl libc. This approach is preferred because musl is small, self-contained, and written in portable C, making it suitable for a minimal kernel environment. The porting process will begin by isolating the kernel's existing system call interface, defined in kernel/syscall.c, to ensure compatibility with musl's expected entry points. Developers must verify that the kernel's memory management, specifically the free-list heap in kernel/heap.c, can satisfy musl's dynamic allocation requirements without causing fragmentation or exhaustion.

Network functionality will be a primary focus, as musl requires robust socket support. The existing network stack, including kernel/tcp.c, kernel/udp.c, and kernel/socket.c, must be audited to ensure it provides the necessary file descriptor semantics and blocking behavior expected by musl's networking layer. Additionally, the virtual file system in kernel/vfs.c must be extended to support the path resolution and file operations that musl performs during startup and library loading. The ELF loader in kernel/elf.c will need adjustments to handle musl's shared object layout and relocation types correctly.

Throughout this process, strict adherence to the CIOS build system is required. No external dependencies should be introduced that violate the freestanding constraint. The goal is to create a stable foundation where musl can operate as the primary user-space library, allowing for the execution of standard POSIX applications within the CIOS environment. This transition will significantly reduce the need for custom C code in user-space services, improving maintainability and security.
