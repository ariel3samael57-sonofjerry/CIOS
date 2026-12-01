# Changelog

## v1.0 — "First Breath" (landed — boot verified in QEMU 2026-11-23)

> History: these items were listed as shipped before the backend
> existed; the claim was corrected to planned, and the backend has
> now been implemented. `examples/kernel_hello.rep` and
> `examples/bare_metal_hello.rep` boot in QEMU and print on COM1.

### Language
- `MemoryMap` primitive: the boot entry fills it from the multiboot
  memory map, `kernel_main` receives it. Fields: `usable_bytes`,
  `total_bytes` (native + interpreter); `entries` (List of
  MemoryRegion) is interpreter-only for now.
- `kernel_main(mmap: MemoryMap) -> Int` is the canonical entry point for
  `rept build --os` and `rept kernel`.

### Tooling
- `rept build --os -T linker.ld` accepts a linker script.
- `rept kernel <file> -o kernel.elf [--linker linker.ld]` produces a
  bootable ELF in one command (32-bit multiboot wrapper around the
  64-bit kernel; the 64-bit ELF is kept as `kernel.64.elf`).
- `print` in `--os` mode calls `rept_serial_print_str` / `_i64` / `_bool` / `_f64`.
- Bare-metal builtins in `--os` mode: `hlt()`, `cli()`, `sti()`, `serial_init()`.

### Crate additions
- `rept-elf` — ELF loader, boot trampoline interface, memory map types.

### Runtime
- `MemoryMap` value in the interpreter, for testability.

## v0.9 — "Naked Spine"
Freestanding build, bare-metal primitives, arena memory, tensor
primitives.

## v0.8 — "Warm Blood"
Native structs, strings, manual memory; full type inference.

## v0.7 — "Cold Blood Rising"
General native backend (scalars), manual memory blocks, type inference
for `let`.

## v0.6 — "Distributed"
JSON wire protocol, spawn_on, serve, generics, region variables.

## v0.5 — "Full Shed"
Structs, methods, NLL, `&mut` write-through, fmt, native backend.

## v0.4 — "Cold Blood"
Structs, field moves, approximate NLL.

## v0.3 — "Scales"
Ownership, borrow checker, strict mode, arity.

## v0.2 — "Hatchling Grows Up"
Closures, ranges, type annotations, real agents, reply protocol.

## v0.1 — "Hatchling"
Initial dynamic interpreter + agent scaffolding.