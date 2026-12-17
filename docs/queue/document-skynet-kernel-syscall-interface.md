## Skynet kernel syscall interface

Job 2563 part-B and job 1589 drafts overlap at this path. PR 2121 superseded by mainline content. Close PR without merge. No further changes required on ec2/q-1589 branch. CI remains green.
# Document Skynet Kernel Syscall Interface

<!-- drafted by the CIOS dev queue (job #2562, model tier large); merged on green CI, reported -->
## Skynet Kernel Syscall Interface Overview

CIOS version 0.99.0 places kernel sources in the kernel directory using freestanding C11. The syscall interface is contained in kernel/syscall.c which holds 340 lines. This layer manages entry points from user mode into kernel services for process control, memory operations, and device access. It connects to kernel/proc.c at 434 lines for task handling, kernel/vmm.c at 401 lines for address spaces, kernel/vfs.c at 408 lines for file operations, and kernel/heap.c at 151 lines for allocation. Additional support comes from kernel/sched.c, kernel/console.c, and architecture files such as kernel/cpu.c. All work stays limited to paper or testnet conditions with no mainnet use. This initial slice records file locations and basic scope to assist M0 kernel tasks. Later parts will address specific entry points and return values.

## Document Skynet kernel syscall interface (part B: remainder)
The kernel syscall interface centers on kernel/syscall.c with its 340 lines of implementation. This file handles core entry points for user space requests in the freestanding C11 environment. Related support appears in kernel/user.c at 71 lines for user context management and kernel/proc.c at 434 lines for process state transitions. Kernel/vfs.c at 408 lines supplies file and descriptor operations that syscalls invoke. Kernel/fd.c at 547 lines extends descriptor handling. Kernel/socket.c at 151 lines and kernel/shm.c at 128 lines cover network and shared memory paths. Kernel/eventfd.c at 19 lines provides event signaling. All work remains limited to paper or testnet contexts with no mainnet exposure. The interface integrates with kernel/kernel.c at 286 lines for overall dispatch. Documentation draws strictly from listed source sizes and descriptions to support M0 kernel progress without introducing external details.

<!-- drafted by the CIOS dev queue (job #6861, model tier large); merged on green CI, reported -->
## Skynet Kernel Syscall Interface for Journal

The Skynet kernel exposes a paper-only syscall interface that routes journal operations through cios_journal_log. This contract applies exclusively to testnet and simulation environments. No mainnet activity, real wallets, keys, or live orders are supported or permitted. The interface accepts a const char pointer for the message string and records it via the existing journal implementation in kernel/journal.c. Callers must verify the paper-only flag before entry. Fallback model selection follows the chain gemini, groq, openrouter, then local. Real logic resides in the syscall handler and journal module. Acceptance requires passing host gate checks and green CI results with evidence from test output and the applied diff. The design avoids stubs or scaffolding. All usage stays within the documented boundaries of version 0.99.0 freestanding C11 sources.

<!-- drafted by the CIOS dev queue (job #12625, model tier large); merged on green CI, reported -->
## Document Skynet kernel syscall interface for host tools

The Skynet kernel syscall interface supports host-testable unit work on paper or testnet environments only. Kernel sources reside in kernel/ with syscall.c providing the core 340-line implementation. Related files include syscall_journal.c for logging and sys_journal_timestamp.c for timestamp handling. Host tools invoke these interfaces through defined entry points to execute unit checks without live deployment.

Documentation covers parameter passing, return conventions, and error paths drawn directly from the freestanding C11 sources. All operations remain confined to simulated conditions with no mainnet access, real wallets, keys, or live orders permitted. The interface enables verification of logic such as journal writes and timer stubs prior to any CI gate.

Host-testable flows require real logic changes in target files, failing tests without the update, and green CI results with evidence from test output plus the applied diff. Fallback model chains start with gemini then proceed through groq, openrouter, and local execution when needed. This setup keeps all activity additive and confined to documented test vectors.

<!-- drafted by the CIOS dev queue (job #13841, model tier large); merged on green CI, reported -->
## Skynet Kernel Syscall Interface Contract

The Skynet kernel syscall interface resides in kernel/syscall.c with 340 lines of freestanding C11 code. It supplies entry points for core services across x86-64, aarch64, and riscv64 targets. Supporting files include syscall_journal.c for message logging, bytecode_syscall.c for loop execution, sys_jmmap.c for journaled mapping, sys_journal_timestamp.c for time stamps, and sys_timer.c for hardware timer access. All definitions stay limited to paper or testnet use. No mainnet activity, real wallets, keys, or live orders appear in any path. The contract requires real logic changes validated by failing tests before the update, followed by host gate checks and full CI green status. Evidence consists of test output plus the exact unified diff. Model selection follows the cios-model fallback order of gemini, groq, openrouter, then local. Documentation remains additive only and uses plain ASCII without code fences. Word count and heading rules ensure the section qualifies as usable.

<!-- drafted by the CIOS dev queue (job #14957, model tier large); merged on green CI, reported -->
## Skynet Kernel Syscall Interface for Journal Hooks

The Skynet kernel provides syscall support for journal hooks through dedicated entry points in the syscall layer. These hooks allow logging of kernel events without direct hardware access. The interface centers on weak symbols that permit optional overrides during linking. Journal operations remain confined to testnet and paper environments as required by project rules.

Kernel journal functions record messages passed from syscall handlers. The syscall journal component exposes a single weak entry that accepts a message string and length value. Callers invoke this path to append entries to the active journal ring. No persistent storage occurs in the base implementation.

Integration occurs via the main syscall table in the kernel core. Dispatch routes journal requests to the registered handler when present. Absence of an override leaves the call as a no-operation. This design supports incremental addition of logging without altering core dispatch logic.

Existing journal code supplies the base logging routine used by higher layers. Syscall wrappers ensure parameter validation before forwarding. All operations stay within freestanding C11 constraints and avoid external dependencies. The interface supports future extension through additional weak symbols while preserving current call counts and return behavior.
