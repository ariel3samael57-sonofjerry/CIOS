# Changelog

## v1.0 — "First Breath" (planned — freestanding backend not yet implemented)

> Correction: the freestanding items below were listed as shipped, but
> the backend was never implemented and `rept build --os` / `rept kernel`
> fail today. They describe the intended v1.0, kept here as the plan.

### Language (planned)
- `MemoryMap` primitive: the bootloader fills it, `kernel_main` receives it.
  Fields: `entries` (List of MemoryRegion), `usable_bytes`, `total_bytes`.
- `kernel_main(mmap: MemoryMap) -> Int` is the canonical entry point for
  `rept build --os` and `rept kernel`.

### Tooling (planned)
- `rept build --os -T linker.ld` accepts a linker script.
- `rept kernel <file> -o kernel.elf [--linker linker.ld]` produces a
  bootable ELF in one command.
- `print` in `--os` mode calls `rept_serial_print_str` / `_i64` / `_bool`.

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