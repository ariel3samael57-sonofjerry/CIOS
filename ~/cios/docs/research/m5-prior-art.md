# M5 Prior Art

<!-- drafted by the CIOS dev queue (job #613, model tier mid); merged on green CI, reported -->
## Research: prior art and design options for Process model and ELF loader (CIOS M5)

CIOS 0.99.0 already has kernel/proc.c, kernel/elf.c, kernel/sched.c, kernel/vmm.c, kernel/syscall.c, kernel/user.c, and kernel/fd.c. Prior art suggests keeping the first process model small. Linux separates task_struct, mm_struct, and files_struct, which is powerful but heavy for a minimal kernel. seL4 uses TCBs, VSpaces, and capability nodes, leaving process policy to user level; that is robust but requires a capability system CIOS does not need yet. Redox and Haiku show scheme and team-style abstractions, while BSDs show a conventional proc table plus execve and an ELF loader. For CIOS M5, recommend one kernel process table with PID, state, parent, address-space root, entry point, and fd table. Use kernel/vmm.c for address spaces and kernel/fd.c for descriptors. The ELF loader in kernel/elf.c should accept static ELF64 only, validate headers, map PT_LOAD segments, zero BSS, set the entry point, and build a fixed user stack. Reject interpreters and dynamic linking. Schedule runnable processes with kernel/sched.c and enter user mode through kernel/user.c and kernel/syscall.c. No demand paging, ASLR, or copy-on-write in M5. Keep all work paper/testnet only; do not boot an OS image on EC2. No GitHub push, PR, or merge before 2026-12-01 06:00 ET.

## Proposed roadmap items

- Define process descriptor: Specify PID, state, parent, address-space root, entry point, and fd table in kernel/proc.c.
- Specify ELF validation: Document static ELF64 header and PT_LOAD checks for kernel/elf.c.
- Map user address space: Describe PT_LOAD mapping, BSS zeroing, and fixed stack setup using kernel/vmm.c.
- Define syscall boundary: List minimal user-entry and syscall return paths across kernel/user.c and kernel/syscall.c.
- Write test plan: Cover malformed ELF, missing segment, and fd inheritance cases as paper tests.
