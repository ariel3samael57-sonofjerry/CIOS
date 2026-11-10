# Native Backend

## v0.8: the "real subset"

The native backend compiles any typed function whose parameters and
return are in:

- `Int`, `Float`, `Bool`
- `Str`
- a user struct whose fields are all in this set, size <= 128 bytes

The body may use:

- `let x = expr`
- `x = expr` (identifier reassignment)
- `p.field = expr` (struct field mutation)
- arithmetic, comparison, `and`/`or`/`not`
- `if` / `else`, `while`
- direct calls to eligible functions
- builtins: `print`, `length`, `str_concat`, `int_to_str`, `alloc`, `free`
- `manual { ... }` blocks

Everything else falls back to the interpreter.

## Layouts

| Type   | Size | Align |
|--------|------|-------|
| Int    | 8    | 8     |
| Float  | 8    | 8     |
| Bool   | 1    | 1     |
| Str    | 16   | 8     |
| Struct | sum  | max   |

`Str` is `{ i8* ptr, i64 len }`. It is passed as two ABI params, not as
an aggregate.

## The C runtime shim

`crates/rept-native/csrc/runtime.c` is compiled by `build.rs` into
`libruntime.a`. Its symbols are what generated code calls for:

- `rept_print_i64`, `rept_print_f64`, `rept_print_bool`, `rept_print_str`
- `rept_str_len`, `rept_str_concat`, `rept_int_to_str`
- `rept_alloc`, `rept_free`

The C shim is not exposed to users directly. It exists so the native
backend has a stable ABI to call into for the standard library.

## Freestanding mode (v0.9)

`rept build --os` uses `FreestandingCompiler` instead of `Compiler`.
Same lowering, different runtime surface:

- Builtins call `rept_serial_print_*`, `rept_alloc`, `rept_port_*`,
  `rept_hlt`, `rept_cli`, `rept_sti` from `csrc/freestanding.c`.
- The emitted object is not PIC and does not assume libc.
- The user's `kernel_main` (or `main`) is `Linkage::Export`; every
  other function is `Linkage::Local`.

## v1.0: `rept kernel`

`rept kernel <file> -o kernel.elf`:

1. Compiles to a freestanding object via `FreestandingCompiler`.
2. Links with `libruntime_freestanding.a` and the user's linker script.
3. Produces an ELF with `kernel_main` as the entry point.

The linker script is either provided via `--linker` or auto-detected
from a `.ld` file next to the source. The script is responsible for
placing `.text` at the load address the bootloader expects (1 MiB for
QEMU multiboot).

## What is not native in v1.0

- Lists, Maps, Ranges
- Closures and captures
- Agents
- Generic functions
- Borrows and `&mut`
- `shared(...)` values
- `MemoryMap` (accepted as a parameter, not natively constructed)
- Tensor operations

Those go through the interpreter, per-function.