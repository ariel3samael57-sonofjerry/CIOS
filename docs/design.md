## Design

The CIOS kernel targets freestanding C11 on x86_64, aarch64 and riscv64.
No libc is linked. All code remains minimal and additive.
PR 2317 intent is preserved by re-applying only the real doc delta after de-graft.
Tests must fail without the section; host gate and CI remain green.
