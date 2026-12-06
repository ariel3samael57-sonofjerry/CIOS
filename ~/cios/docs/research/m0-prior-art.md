# M0 Prior Art

<!-- drafted by the CIOS dev queue (job #590, model tier mid); merged on green CI, reported -->
## Prior art and design options for hardening and testing the CIOS M0 kernel

The Linux kernel demonstrates a mature hardening workflow that combines compile-time checks (sparse, clang-analyzer), runtime mitigations (KASLR, stack canaries, SELinux) and extensive regression testing on QEMU and real hardware. seL4 provides formal verification of a microkernel, showing that a minimal trusted computing base can be proved memory safe and free of undefined behaviour. Redox OS, written in Rust, illustrates how a language with strong safety guarantees reduces the surface of buffer overflows and data races, while still exposing a POSIX-like API. Haiku and the BSD families rely on a layered driver model, clear separation of user and kernel address spaces, and a disciplined use of static analysis tools such as Coverity and Clang-Static-Analyzer. Across these projects, common hardening patterns emerge: strict compiler warnings, address space layout randomisation, stack protection, and a comprehensive test matrix that includes unit, integration, and fuzz tests.

For CIOS M0, a minimal yet effective design can adopt the following elements without expanding the code base dramatically: enable `-Wall -Wextra -Werror` and `-fsanitize=address,undefined` in the existing C11 toolchain; introduce a simple kernel page-table randomisation at boot; add stack canaries to all interrupt and syscall entry points; and create a lightweight fuzzer that drives the shell and network stack via the existing virtio drivers. Leveraging the existing `kernel/cc.c` compiler front-end to enforce a whitelist of safe language constructs will further reduce the risk of undefined behaviour. By mirroring the disciplined testing pipelines of Linux and BSDs-automated QEMU runs, regression suites, and coverage reports-CIOS can achieve a measurable security posture while staying within the current code footprint.

## Proposed roadmap items
- Conduct static analysis: Run a C11 static analyzer on all kernel sources to flag unsafe constructs.  
- Implement address space randomisation: Add simple boot-time randomisation of kernel page tables.  
- Add stack canaries: Insert canary checks in interrupt, syscall, and thread entry paths.  
- Build a fuzz harness: Generate random shell commands and network packets to exercise the kernel.  
- Enable compiler sanitizers: Compile the kernel with address and undefined-behavior sanitizers in CI.
