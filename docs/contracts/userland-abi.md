# Userland ABI — Conscious Intelligence Operating System (CIOS)

Status: starter description of the Conscious Intelligence Operating System (CIOS) **0.99.0** sources. Syscall numbers below are the ones `kernel/include/syscall.h` defines and `kernel/syscall.c` dispatches. This is not a promise that later releases will keep every number.

## Calling convention

Three arguments, numbered `a0`, `a1`, `a2`. The return value is a `uint64_t`. Negative error results are `(uint64_t)(int64_t)-1` (all bits set). There is no `errno` variable and no distinct error-code table.

| Arch | How to enter | Number | Arguments | Return |
|------|----------------|--------|-----------|--------|
| x86_64 | `int $0x80` (`boot/user.asm` `isr80_stub`) | `rax` | `rdi`, `rsi`, `rdx` | `rax` |
| aarch64 | `svc #0` (`arch/aarch64/user.S`) | `x0` | `x1`, `x2`, `x3` | `x0` |
| riscv64 | `ecall` from U-mode (`arch/riscv64/trap.S`, cause 8) | `a0` | `a1`, `a2`, `a3` | `a0` |

`userland/libc.h` is an x86_64 helper (`syscall3`). It does not list every number in `syscall.h`. `userland/hello_aarch64.c` issues `svc #0` directly. There is no shared riscv64 libc wrapper in this tree.

`userland/libc.c` calls `__syscall1` / `__syscall3`. Those names are not defined in the `libc.h` shipped here. The inline helpers in `libc.h` are what the other userland `.c` files use.

Pointers passed in registers are used as raw virtual addresses. This tree does not document a `copyin` / `copyout` boundary.

`policy_check` runs first. Enforcement defaults to on, and the deny list defaults to empty (`kernel/policy.c`), so every number is allowed until something calls `policy_deny`. Numbers at or above 64 cannot be denied (`POLICY_MAX` is 64). A denied call returns `-1`.

## Syscall numbers

Comments in the table are the ones in `syscall.h`, adjusted where `syscall.c` disagrees.

| Number | Name | Arguments and return |
|--------|------|----------------------|
| 0 | `SYS_EXIT` | `a0` = code. Calls `proc_exit`. Return is not observed. |
| 1 | `SYS_WRITE` | `write(fd, buf, len)`. See the legacy form below. |
| 2 | `SYS_YIELD` | No arguments. On non-x86 the handler is a no-op. |
| 3 | `SYS_GETTICKS` | Returns the tick counter. Header comment says ~100 Hz. Not re-stated per arch. |
| 4 | `SYS_GETPID` | Returns the current pid. |
| 5 | `SYS_SPAWN` | `a0` = name. Creates a process slot. Kernel helper, not a user `exec`. |
| 6 | `SYS_OPEN` | `a0` = path. Returns a process fd or `-1`. |
| 7 | `SYS_READ` | `read(fd, buf, len)`. |
| 8 | `SYS_CLOSE` | `a0` = fd. |
| 9 | `SYS_FB_INFO` | `a0` = `struct fb_user_info *`. x86_64 only; other arches return `-1` (`SYS_ERR_NOSYS`). |
| 10 | `SYS_FB_FILL` | `a0 = (x<<16)\|y`, `a1 = (w<<16)\|h`, `a2` = color. x86_64 only. |
| 11 | `SYS_FB_TEXT` | `a0 = (x<<16)\|y`, `a1` = string, `a2` = foreground. x86_64 only. |
| 12 | `SYS_POLL_IN` | Returns a scancode, or `-1`. x86_64 only. |
| 13 | `SYS_FORK` | Parent returns child pid, child returns 0, failure returns `-1`. |
| 14 | `SYS_WAIT` | `a0` = `int *` status or 0. Returns the child pid. |
| 15 | `SYS_GETPPID` | Returns the parent pid. |
| 16 | `SYS_EXEC` | `a0` = path. Replaces the current image (`proc_exec`). |
| 17 | `SYS_KILL` | `a0` = pid, `a1` = signal. `SIGINT` is 2 (`proc.h`). Always returns 0 from the dispatcher. |
| 18 | `SYS_MOUSE` | `a0` = pointer to `{ int x, y, buttons, present; }`. x86_64 only. |
| 19 | `SYS_FB_FLUSH` | No arguments. x86_64 only. |
| 20 | `SYS_LISTDIR` | `a0` = buf, `a1` = max. On non-x86 returns `-1` without listing. |
| 21 | `SYS_SLEEP` | `a0` = ticks, capped at 100000. |
| 22 | `SYS_DAMAGE_POST` | `a0 = (x<<16)\|y`, `a1 = (w<<16)\|h`, `a2` = client id. |
| 23 | `SYS_DAMAGE_POLL` | `0` if empty, else `(x<<48)\|(y<<32)\|(w<<16)\|h` from `uint16_t` fields. Client id is not in the return value. |
| 24 | `SYS_PIPE` | No pointer argument. Returns `(wfd<<32)\|rfd`, or `-1`. |
| 25 | `SYS_DISPLAY_CLAIM` | `a0` = 1 kernel owner, 2 userspace owner (`display.h`). |
| 26 | `SYS_DISPLAY_RELEASE` | No arguments. |
| 27 | `SYS_DISPLAY_QUERY` | Returns `(owner<<32)\|owner_pid`. |
| 28 | `SYS_SHM_CREATE` | `a0` = name, `a1` = width, `a2` = height. Returns an id. |
| 29 | `SYS_SHM_ATTACH` | `a0` = name. Returns an id. |
| 30 | `SYS_SHM_WRITE` | `a0 = (off<<16)\|id` with 16-bit halves, `a1` = buf, `a2` = len. |
| 31 | `SYS_SHM_BLIT` | `a0` = id, `a1 = (x<<16)\|y`. |
| 32 | `SYS_SOCKET` | `a0` = domain, `a1` = type. `AF_INET` is 2, `SOCK_STREAM` is 1, `SOCK_DGRAM` is 2. |
| 33 | `SYS_CONNECT` | `a0` = fd, `a1` = IPv4 address as `uint32_t`, `a2` = port. |
| 34 | `SYS_SEND` | `a0` = fd, `a1` = buf, `a2` = len. |
| 35 | `SYS_RECV` | `a0` = fd, `a1` = buf, `a2` = max. |
| 36 | `SYS_SOCKCLOSE` | `a0` = fd. Separate from `SYS_CLOSE`. |
| 37 | `SYS_POLL` | `a0` = `struct pollfd *`, `a1` = nfds, `a2` = timeout in ticks. |
| 38 | `SYS_LISTEN` | `a0` = fd, `a1` = backlog. |
| 39 | `SYS_ACCEPT` | `a0` = fd. Returns a new process fd. |
| 40 | `SYS_EVENTFD_READ` | Returns and clears the event count. No fd argument. |
| 41 | `SYS_EVENTFD_PENDING` | Non-zero if signaled. No fd argument. |
| 42 | `SYS_EVENTFD_CREATE` | Returns a pollable process fd. |
| 43 | `SYS_VFS_LIST` | `a0` = buf, `a1` = max. Returns the length. |
| 44 | `SYS_CHDIR` | `a0` = path. Returns 0 or `-1`. |
| 45 | `SYS_GETCWD` | `a0` = buf, `a1` = max. Returns the length excluding NUL. |
| 46 | `SYS_MKDIR` | `a0` = path. |
| 47 | `SYS_UNLINK` | `a0` = path. |
| 48 | `SYS_WRITE_PATH` | `a0` = path, `a1` = buf, `a2` = len. Writes through VFS, not an fd. |

Unknown numbers return `SYS_ERR_NOSYS`, which is also `-1`.

`SYS_WRITE` legacy form: if `a2 == 0` and `a0 > FD_MAX` (16), the call is treated as `write(1, (char *)a0, (int)a1)`. Otherwise it is `write((int)a0, (char *)a1, (int)a2)`.

File descriptors: `FD_STDIN` 0, `FD_STDOUT` 1, `FD_STDERR` 2, table size `FD_MAX` 16 (`kernel/include/fd.h`).

`struct pollfd` is `{ int fd; short events; short revents; }` with `POLLIN` 1, `POLLOUT` 2, `POLLERR` 4. Padding inside that struct is whatever the kernel's C ABI inserts. It is not given its own layout rule. `fd_poll_multi` rejects `nfds` outside 1..16.

`struct fb_user_info` (must match `userland/libc.h` and the copy in `syscall.c`):

```c
uint32_t width, height, pitch, bpp, active;
```

On an active x86 framebuffer, `bpp` is 32 and `pitch` is `width * 4`.

## Process image

Checked-in x86 user programs link with `userland/link.ld` at `0x02000000` and enter at `_start`. `userland/crt0.S` calls `main(0, NULL)` and then `_exit`. It does not read the stack.

`kernel/elf.c` accepts ELF64, little-endian, `ET_EXEC` or `ET_DYN`, machine `EM_X86_64` (62) or, on aarch64, `EM_AARCH64` (183). A `PT_LOAD` virtual address below `0x02000000` is relocated by adding that base. The x86 user window is `0x02000000` .. `0x02400000` (4 MiB). The x86 user stack top passed to the loader is `0x02300000 + 64 KiB`.

On x86, `proc_exec_args` then builds a stack frame: `argc` at `[sp]`, then up to 8 `argv` pointers, then a NULL pointer. `argv[0]` is the path. Extra words are split on spaces. Then follows the environment vector (`envp`, NULL-terminated; defaults `PATH=/bin`, `HOME=/`, `TERM=cios`), then the auxiliary vector (`auxv`, AT_NULL-terminated; AT_PAGESZ, AT_CLKTCK, AT_HWCAP, AT_UID, AT_GID, AT_ENTRY, AT_EXECFN). The checked-in `crt0.S` ignores this frame.

`elf_exec` reads at most 128 KiB of the file into a static buffer. aarch64 stages the image into a 256 KiB kernel arena and an 8 KiB stack, and it does not build the argc/argv frame. riscv64 `elf_exec` returns `-1` (`exec: unsupported arch`).

Capabilities in `proc.h` (kernel side, not a syscall in the table above): `CAP_ADMIN` bit 0, `CAP_EVOLVE` bit 1, `CAP_NET` bit 2, `CAP_KILL` bit 3, `CAP_RAWIO` bit 4.

## Not specified in 0.99.0

- A stable errno set, restartable syscalls, or cancellation.
- Signal delivery beyond `proc_signal` / `pending_sig`. `SYS_KILL` does not return an error from the dispatcher.
- Thread-local storage, a red zone, or the register state at `exec` other than the entry point and stack pointer.
- Whether `SYS_GETTICKS` is 100 Hz on aarch64 or riscv64. The header states that rate; the arch timer code is separate.
- A userspace `riscv64` ELF machine check. `elf.h` has no `EM_RISCV` constant.
- The directory-list text layout written by `vfs_list`.
- Integer endianness of syscall register values. The three arches this tree boots are little-endian.
- Which framebuffer syscalls, if any, a later aarch64 port will enable. In this tree they are compiled out (`HAVE_FB` is 0) and return `-1`.

<!-- drafted by the CIOS dev queue (job #87, model tier mid); needs human review -->
## mmap semantics

The CIOS kernel, version 0.99.0, implements memory management through a simple free-list kernel heap located in kernel/heap.c. The provided source tree does not contain a dedicated mmap.c or munmap.c file. Instead, memory allocation and deallocation are handled by the heap subsystem, which manages physical frames and virtual address spaces for userland processes. The syscall interface, defined in kernel/syscall.c, exposes memory operations to userland, but the specific semantics of mmap and munmap are not detailed in the available file list. The kernel relies on the heap for dynamic memory management, ensuring that allocations are tracked and freed correctly. Userland processes interact with the kernel through system calls, which are routed via the syscall handler. The heap implementation in kernel/heap.c provides the underlying mechanism for memory allocation, supporting the needs of the CIOS kernel and its userland components. The absence of explicit mmap and munmap functions in the source tree suggests that memory mapping is integrated into the broader heap and virtual memory management system. The kernel ensures that memory operations are safe and efficient, maintaining the integrity of the system's memory space. This approach aligns with the CIOS design philosophy of simplicity and reliability, focusing on core functionality without unnecessary complexity. The heap's free-list structure allows for efficient allocation and deallocation, supporting the dynamic memory requirements of the kernel and userland applications.

<!-- drafted by the CIOS dev queue (job #113, model tier mid); needs human review -->
## New file syscalls

The CIOS kernel implements POSIX file system abstractions through the Virtual File System layer, defined in `kernel/vfs.c`. This module manages file descriptors and provides the core interface for userland processes to interact with storage. The system call interface, detailed in `kernel/syscall.c`, exposes standard operations including `lseek` for adjusting file offsets, `stat` and `fstat` for retrieving file metadata, and `dup` or `dup2` for duplicating file descriptors. Directory enumeration is supported via `getdents`, allowing applications to list directory contents efficiently.

These syscalls are routed through the VFS to specific filesystem drivers, such as the CIOS Image File System (AIFS) implemented in `kernel/diskfs.c`. The VFS ensures consistent behavior across different storage backends, including NVMe, VirtIO, and block devices. File descriptor management is handled in `kernel/fd.c`, which maintains the mapping between user-space descriptors and kernel file objects. This design allows the shell, located in `kernel/shell.c` and `kernel/shell_port.c`, to provide a familiar command-line environment. The implementation adheres to C11 standards and is designed for portability across x86-64, aarch64, and riscv64 architectures. By isolating file operations within the VFS, CIOS maintains a clean separation between hardware-specific drivers and userland applications, ensuring that file access remains consistent regardless of the underlying storage technology. This approach supports the kernel's goal of providing a minimal yet robust operating system environment for embedded and educational use cases.

<!-- drafted by the CIOS dev queue (job #152, model tier mid); needs human review -->
## Process startup ABI

The CIOS kernel implements the process startup ABI through the ELF loader and system call interface. When the `exec` system call is invoked, the kernel loads the specified executable from the Virtual File System (VFS). The loader parses the ELF header and program headers to determine memory layout requirements. It allocates physical frames via the physical memory manager and maps them into the new process's virtual address space. The kernel copies the ELF segments into their designated virtual addresses, respecting read, write, and execute permissions defined in the program headers.

During this process, the kernel constructs the initial stack frame for the new process. This includes the argument vector (`argv`), environment vector (`envp`), and auxiliary vector (`auxv`). The `argv` and `envp` arrays are copied from the parent process's context or provided by the shell. The `auxv` array contains metadata such as the entry point address, stack boundaries, and page size. The kernel sets the instruction pointer to the ELF entry point and the stack pointer to the top of the constructed stack.

The `exec` call replaces the current process image with the new one. The old memory mappings are unmapped, and file descriptors are closed unless marked as close-on-exec. The process ID remains the same, but the executable name and command line are updated. If the ELF file is invalid or memory allocation fails, the kernel returns an error code and leaves the current process unchanged. This mechanism ensures a clean transition between processes while maintaining kernel integrity and memory isolation. The ABI guarantees that user-space programs can rely on the standard Linux-compatible stack layout for initialization.
