# Vision

Reptilian exists to fill the "missing middle ground" between Python
(easy, slow) and Rust (fast, hard). It bets on four features:

1. Provable memory safety without Rust's learning cliff.
2. A gradual type system that starts dynamic and can become fully static.
3. First-class concurrency via agents (Erlang-style, zero data races).
4. A batteries-included, single-binary toolchain.

v0.9 added a fifth pillar: **Reptilian is meant to be the language you
write the kernel in, not just the language you write the app in.**

v1.0 makes that concrete: `kernel_main` is a Reptilian function. The
bootloader hands control to code you wrote in this language, and that
code prints to a serial console before any OS exists.

The path from here to a booting AI OS is documented in
`docs/12-os-roadmap.md`.