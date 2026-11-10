# Reptilian

A programming language for concurrent software with a low learning curve
and a clear path to native performance.

Status: **v1.0 "First Breath"** — the kernel entry point is a Reptilian
function.

## Build

    cargo build --release

## Usage

    rept run    <file.rep>             # tree-walking interpreter
    rept run    --jit <file.rep>       # JIT typed functions
    rept run    --connect <addr> <file.rep>
    rept build  <file.rep> -o out      # native executable
    rept build  --os <file.rep> -o out.o [-T linker.ld]   # freestanding object
    rept kernel <file.rep> -o kernel.elf [--linker linker.ld]   # bootable ELF
    rept check  [--strict] <file.rep>  # types + borrow + manual + arena + tensor
    rept fmt    [-w] <file.rep>        # canonical formatter
    rept serve  <port>                 # supervisor
    rept repl

## What works in v1.0

- Kernel entry point: a Reptilian `kernel_main` boots in QEMU when
  linked with `rept-elf`
- `MemoryMap` primitive filled by the bootloader
- Serial console is the default `print` in `--os` mode
- `rept kernel` produces a bootable ELF in one command
- Everything from v0.9: freestanding build, bare-metal primitives,
  arena memory, tensor primitives

## Docs

Start at `docs/00-vision.md`, then `docs/12-os-roadmap.md`.