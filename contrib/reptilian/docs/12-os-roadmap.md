# OS Roadmap

This document tracks the path from v1.0 to a booting AI OS.

## v1.0 — "First Breath" — LANDED (verified 2026-11-23)

**Goal: the kernel entry point is a Reptilian function.**

> History: this milestone was marked LANDED before the freestanding
> backend existed; the claim was corrected to PLANNED, and the backend
> has now been implemented and verified by booting in QEMU.

What landed:

- `rept build --os -T linker.ld` emits a freestanding object.
- `rept kernel <file> -o kernel.elf` links it into a bootable ELF in
  one command. The 64-bit kernel is wrapped in a 32-bit multiboot
  image (see `rept-cli/src/kernel.rs`) because QEMU's `-kernel`
  loader only accepts 32-bit ELFs.
- `MemoryMap` filled by the boot entry from the multiboot memory map
  (`usable_bytes` / `total_bytes`; `entries` is interpreter-only).
- `print` routes to the serial console in `--os` mode.
- Multiboot header + 32-bit to 64-bit trampoline in the C runtime
  (`crates/rept-native/csrc/boot.S`, `boot.c`).

What it looks like:

    rept kernel examples/kernel_hello.rep -o kernel.elf
    qemu-system-x86_64 -kernel kernel.elf -serial stdio -display none

You see `hello from reptilian` followed by the usable-memory byte
count on COM1 (133688320 with `-m 128`), then the kernel halts.

## v1.1 — "First Interrupt"

Goal: **the kernel takes interrupts.**

What lands:

- `interrupt_handler(fn)` annotation. The compiler emits a trampoline
  that saves registers, calls the Reptilian function, restores, and
  `iretq`s.
- IDT setup in the freestanding runtime; the user supplies handler
  functions by name.
- Paging primitives: `map_page(virt, phys, flags)` and
  `unmap_page(virt)` in the freestanding runtime; Reptilian wrappers.
- A keyboard driver: PS/2 input becomes a `KeyEvent` in a Reptilian
  ring buffer.

## v1.2 — "First File"

Goal: **the kernel reads and writes a filesystem.**

What lands:

- A minimal VFS: inodes, directories, files as Reptilian structs.
- `open`, `read`, `write`, `close`, `stat` as freestanding primitives.
- A Reptilian block device driver implementing a defined interface.
- The first self-hosted component: a Reptilian file-system checker
  that runs at boot.

## v1.3 — "First Neuron"

Goal: **the kernel runs a real neural network.**

What lands:

- Vectorized tensor ops: `matmul`, `add`, `relu` with SSE2/AVX2.
- A small `nn { ... }` library in Reptilian.
- A `model { ... }` block with automatic gradient tracking. The
  compiler generates both forward and backward passes.

## v1.4 — "First Inference"

Goal: **the kernel boots, runs inference, and prints the answer.**

What lands:

- `rept kernel --model <file>` compiles a model into the kernel.
- The model's arena is reserved at link time. Zero allocation at
  inference time.
- The AI OS's first demonstration.

## v2.0 — "First Human"

Goal: **the user writes everything.**

What lands:

- A shell in Reptilian. `rept kernel shell.rep` drops into a REPL on
  serial.
- A framebuffer driver. Text mode first, graphics later.
- Self-hosting: the Reptilian compiler is written in Reptilian and
  bootstraps itself.
- The Rust bootloader is the only remaining non-Reptilian code, and
  that boundary is the v2.1 goal.

## The hybrid philosophy

> Use Reptilian for the "Brain," not the "Body."

The Body (boot chain, paging, interrupts) stays Rust until v2.0.
The Brain (tensors, inference, models) is Reptilian from v1.3.
v2.0 is where the two merge.

Until v2.0, the boundary is not a limitation. It is a design
discipline that keeps the OS honest.