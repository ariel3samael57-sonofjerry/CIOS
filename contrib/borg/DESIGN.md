# Design

<!-- drafted by the CIOS dev queue (job #413, model tier mid); merged on green CI, reported -->
## BORG Language Design

BORG is a language design for IoT and IOTA autonomous programming, tracked as a milestone in CIOS. CIOS version 0.99.0 is a small operating system kernel written in freestanding C11, with sources in kernel/. The kernel already includes a minimal C subset compiler, cios-cc, in kernel/cc.c, which targets the CIOS kernel shell. BORG design can reuse lessons from that compiler and from the kernel’s existing subsystems.

The language targets constrained IoT devices and IOTA-based autonomous agents. It should support deterministic execution, small memory footprints, and safe interaction with hardware. The CIOS kernel provides drivers for virtio, NVMe, ENA, and network stacks such as ARP, DHCP, IPv4, TCP, UDP, and TFTP. BORG programs may need to call into these through a stable interface.

Autonomy implies scheduling and isolation. CIOS has a scheduler in kernel/sched.c, processes in kernel/proc.c, and a virtual memory manager in kernel/vmm.c. BORG should define how tasks are spawned, how memory is managed, and how faults are handled, using kernel/except.c and kernel/panic.c.

IOTA integration is paper/testnet only. No mainnet, no real wallets, no live trading. BORG design must respect that constraint. The language should not embed secrets or keys. It should support signed updates via kernel/update_sig.c, which uses CRC32.

The design should be additive only. Never delete or overwrite Drive files. Prefer changes in Skynet, Reptilian, AI lang, or SEAL. Python and shell are only for bootstrap. Unified diffs must apply with git apply.

## Design Overview

The BORG core is designed as a lightweight and efficient operating system kernel, focusing on simplicity and performance. It comprises four primary components: the lexer, parser, interpreter, and Command Line Interface (CLI). These components work together to provide a robust environment for executing commands and managing system resources.

### Lexer

The lexer is responsible for breaking down input into tokens. It processes raw text and converts it into meaningful units that can be understood by the parser. This component ensures that the input is correctly parsed and interpreted, maintaining the integrity of the command execution process.

### Parser

The parser takes the output from the lexer and constructs an abstract syntax tree (AST). This AST represents the structure of the command and its arguments, allowing the interpreter to execute the command accurately. By parsing the input, the parser ensures that the command is syntactically correct and ready for execution.

### Interpreter

The interpreter evaluates the AST produced by the parser. It executes the commands based on their structure and arguments, performing actions such as file operations, system calls, and other tasks. The interpreter handles the logic and control flow, ensuring that each command is executed efficiently and effectively.

### Command Line Interface (CLI)

The CLI provides a user interface for interacting with the BORG core. It accepts user input, passes it through the lexer and parser, and then executes the command using the interpreter. The CLI also displays the results of the command execution, providing feedback to the user. This component ensures that users can easily interact with the system and perform various tasks.

Overall, the BORG core's design emphasizes modularity and separation of concerns, making it easy to extend and maintain. Each component plays a critical role in ensuring the system's functionality and reliability.

## Test Design

<!-- drafted by the CIOS dev queue (job #1894, model tier mid); relocated 2026-12-05 from contrib/borg/tests/test_iota.py, where it had been appended as raw markdown inside a Python file -->

The Borg test suite validates the core functionalities of the Borg IOTA and IoT modules by running unit tests (test_iota.py, test_iot.py, test_core.py) and end-to-end tests (test_e2e.py). These tests are crucial for ensuring the reliability and correctness of the Borg components.

To achieve this, the test runners point directly at the relevant modules within the Borg source tree. This approach ensures that the tests are executed against the actual implementation rather than mock objects, providing a more accurate representation of the system behavior in a production-like environment.

By automating these tests, we can catch regressions early and maintain high standards of quality for the Borg language. This systematic testing strategy is essential for continuous integration and delivery pipelines, enabling developers to make informed decisions based on reliable test results.
