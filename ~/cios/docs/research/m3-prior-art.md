# M3 Prior Art

<!-- drafted by the CIOS dev queue (job #611, model tier mid); merged on green CI, reported -->
## Research: prior art and design options for System calls and ABI (CIOS M3)

This survey uses public documentation only. Linux shows a stable numeric syscall table, errno returns, per-process fd tables, and VFS dispatch. seL4 favors capability-based IPC and explicit handles rather than a broad POSIX surface. Redox uses scheme-based paths and fd-centric services. Haiku keeps BeOS-style ports and thin syscall wrappers. The BSDs keep traditional syscall tables with compatibility layers and tracing hooks. CIOS 0.99.0 already has kernel/syscall.c (340 lines), kernel/user.c (71 lines), kernel/fd.c (486 lines), kernel/vfs.c (408 lines), kernel/proc.c (434 lines), and kernel/elf.c (389 lines). A minimal CIOS design should use a small fixed syscall table, numeric IDs, a documented register ABI for x86-64, strict user-pointer and length validation, copy-in/copy-out helpers, negative errno-style returns, a per-process fd table, VFS dispatch, and ELF entry setup. Keep the ABI versioned and narrow; do not copy POSIX breadth. Use kernel/cc.c and kernel/shell_port.c as paper-only test surfaces for user-visible calls.

## Proposed roadmap items

- Draft syscall ABI table: document numeric IDs, register conventions, errno values, and pointer validation rules for kernel/syscall.c.
- Add ABI conformance tests: write paper-only test vectors for fd, VFS, process, and ELF paths without booting an OS image on EC2.
- Review capability boundaries: compare seL4-style explicit handles with the CIOS fd table and record a minimal capability note.
- Prototype copy-in/copy-out helpers: specify bounds checks and fault handling for user pointers in kernel/syscall.c.
- Document compatibility policy: define versioning and deprecation rules, with merge held until 2026-12-01 06:00 ET.
