# Native Backend

## The native subset

The native backend compiles any typed function whose parameters and
return are in:

- `Int`, `Float`, `Bool`
- `Str` (as a parameter or a return value)
- a user struct as a parameter (fields are not yet accessible) whose
  fields are all in this set, size <= 128 bytes

The body may use:

- `let x = expr` (annotated or not)
- `x = expr` (identifier reassignment)
- `p.field = expr` (struct field mutation)
- arithmetic, comparison — including float comparisons, bool
  equality, and string equality (`==` / `!=` compare contents) —
  `and`/`or`/`not`
- `if` / `else`, `while`, `for x in start..end` / `start..=end`
- expression-bodied functions: the last expression is the return
  value, as in the interpreter
- direct calls to eligible functions (including `Str` arguments and
  `Str` returns)
- builtins: `print` (including struct values, printed as
  `Name { field: value, ... }`), `length`, `str_concat`,
  `int_to_str`, `alloc`, `free`
- `manual { ... }` blocks
- `nil`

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
- `rept_str_len` (counts characters, like the interpreter),
  `rept_str_eq`, `rept_str_concat`, `rept_int_to_str`,
  `rept_float_to_str`, `rept_bool_to_str`
- `rept_alloc`, `rept_free`

The freestanding runtime (`csrc/freestanding.c`) provides the same
string helpers (allocated from the bump heap) plus the serial
printers, so kernels can use `length`, `str_concat`, `int_to_str`,
and string equality too. The JIT registers the host symbols by
address at startup (`emit.rs`, `new_jit`); without that, the linker
drops them as unreferenced and the JIT cannot resolve them.

The C shim is not exposed to users directly. It exists so the native
backend has a stable ABI to call into for the standard library.

## Freestanding mode (v0.9)

`rept build --os` uses `FreestandingCompiler` instead of `Compiler`.
Same lowering, different runtime surface:

- Builtins call `rept_serial_print_*`, `rept_alloc`, `rept_port_*`,
  `rept_hlt`, `rept_cli`, `rept_sti` from `csrc/freestanding.c`.
- The emitted object is not PIC and does not assume libc.
- All compiled functions are `Linkage::Export`.

## v1.0: `rept kernel`

`rept kernel <file> -o kernel.elf`:

1. Compiles to a freestanding object via `FreestandingCompiler`.
2. Links with `libruntime_freestanding.a` and the user's linker script
   into a 64-bit ELF (kept as `kernel.64.elf` for debugging).
3. Wraps it in a 32-bit multiboot image (see
   `crates/rept-cli/src/kernel.rs`), because QEMU's `-kernel` loader
   only accepts 32-bit ELFs. The wrapper's entry is a stub that jumps
   to the `_start` trampoline in the C runtime, which switches to long
   mode, builds the `MemoryMap` from the multiboot memory map, and
   calls `kernel_main`.

The linker script is either provided via `--linker` or auto-detected
from a `.ld` file next to the source. The script is responsible for
placing `.text` at the load address the bootloader expects (1 MiB for
QEMU multiboot).

## What is not native

- Lists, Maps, indexing (ranges work, but only as `for` iterators)
- Closures and captures; nested `fn` definitions
- Agents and messaging
- Generic functions
- Borrows (`&x`, `*p`), `move`, `shared(...)` values
- Method calls (`p.method()`); struct parameters cannot have their
  fields read, and structs cannot be passed or returned
- Arena blocks
- Tensor operations

`MemoryMap` is accepted as a `kernel_main` parameter and filled by
the boot entry from the multiboot memory map; `entries` is
interpreter-only (`usable_bytes` / `total_bytes` work natively).

Those go through the interpreter, per-function. When a construct is
not supported, the emitter reports which one and why instead of a
bare `unsupported` error.