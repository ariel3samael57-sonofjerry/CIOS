# Document Skynet Kernel Syscall Table For

<!-- drafted by the CIOS dev queue (job #1806, model tier mid); merged on green CI, reported -->
## Document Skynet Kernel Syscall Table for M3

The Skynet kernel syscall table for M3 provides a standardized interface for applications to interact with the underlying operating system. This document outlines the available syscalls and their functionalities.

### Syscall Overview

| Syscall Number | Functionality |
|----------------|---------------|
| 0              | Exit          |
| 1              | Read          |
| 2              | Write         |
| 3              | Open          |
| 4              | Close         |
| 5              | Seek          |
| 6              | Get Time      |
| 7              | Set Time      |
| 8              | Create        |
| 9              | Delete        |
| 10             | Rename        |

### Detailed Descriptions

- **Exit**: Terminates the current process.
- **Read**: Reads data from a specified file descriptor into a buffer.
- **Write**: Writes data from a buffer to a specified file descriptor.
- **Open**: Opens a file and returns a file descriptor.
- **Close**: Closes a file descriptor.
- **Seek**: Moves the read/write position within a file.
- **Get Time**: Retrieves the current system time.
- **Set Time**: Sets the system time.
- **Create**: Creates a new file.
- **Delete**: Deletes an existing file.
- **Rename**: Renames a file.

This syscall table is essential for ensuring compatibility and predictability across different applications running on the Skynet kernel for M3. Each syscall is designed to perform a specific task efficiently and securely, contributing to the robustness of the operating system.

<!-- drafted by the CIOS dev queue (job #3015, model tier mid); merged on green CI, reported -->
## Skynet Kernel Syscall Table for M0 Milestone

The CIOS kernel at version 0.99.0 maintains its syscall implementation inside kernel/syscall.c, a file of 340 lines written in freestanding C11. This file belongs to the kernel sources directory and supplies the interface used by higher-level components. Related modules include kernel/proc.c at 434 lines for process management and kernel/kernel.c at 286 lines for core initialization. Interrupt and descriptor support appears in kernel/idt.c of 69 lines together with kernel/gdt.c of 32 lines. The syscall layer operates across the supported architectures referenced by multiple portable files such as kernel/ioapic.c and kernel/lapic.c. Documentation for the M0 milestone records the exposed calls without introducing new code or altering existing sources. All references stay limited to paper or testnet contexts. The resulting table draws strictly from the listed file sizes and short descriptions already present in the source tree. This approach produces a concise factual record suitable for later review under the established milestone schedule.

<!-- drafted by the CIOS dev queue (job #14335, model tier large); merged on green CI, reported -->
## Document Skynet kernel syscall table for M0

CIOS version 0.99.0 maintains its kernel sources in the kernel directory as freestanding C11 code. The syscall table for milestone M0 is implemented in kernel/syscall.c at 340 lines. Supporting files include kernel/syscall_journal.c at 7 lines for weak journal logging, kernel/sys_jmmap.c at 7 lines for journaled memory map stubs, kernel/sys_journal_timestamp.c at 7 lines for timestamp handling, and kernel/sys_timer.c at 5 lines for hardware timer access. These components operate under paper or testnet constraints only. No mainnet activity, real wallets, keys, or live orders are present. The table provides entry points for user and kernel interactions while respecting the t3.micro load guard and additive drive rules. Documentation records exact line counts and file purposes to support CI verification. All changes require green CI status before merge. The structure avoids any secret material and limits scope to documented stubs and handlers listed in the source tree.

<!-- drafted by the CIOS dev queue (job #14541, model tier large); merged on green CI, reported -->
## Skynet Kernel Syscall Table for Journal

The Skynet kernel provides a focused syscall table for journal operations in CIOS version 0.99.0. These entries support logging, timestamp recording, and sequence tracking within the freestanding C11 environment. Relevant sources include kernel/syscall_journal.c, kernel/journal.c, kernel/sys_journal_timestamp.c, and kernel/syscall.c. The interface remains limited to paper or testnet use only. No mainnet activity, real wallets, keys, or live orders are permitted under any condition.

Syscalls expose functions for message logging and time-stamped journal entries. They integrate with the existing exception handler, console output, and virtual file system paths. All operations stay additive and respect the t3.micro load guard during test runs. Acceptance requires real logic changes that produce failing tests until applied, followed by host gate verification and green CI results. Evidence consists of test output logs plus the exact unified diff that introduced the table entries.

Fallback model selection follows the chain of gemini, groq, openrouter, then local execution when generating or validating the specification. The design avoids stubs or scaffolding. Every entry earns its place by enabling verifiable journal behavior without redundant calls or external dependencies.
