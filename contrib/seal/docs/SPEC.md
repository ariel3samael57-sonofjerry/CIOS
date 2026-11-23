# SEAL 3.5.0 Language Spec (core subset)

**Status:** Stable production core for 3.5. Extensions outside this document may evolve.

## 1. Lexical
- Comments: `//` line comments
- Identifiers: `[A-Za-z_][A-Za-z0-9_]*`
- Keywords: `fn`, `let`, `mut`, `return`, `if`, `else`, `while`, `for`, `in`, `break`, `continue`, `struct`, `enum`, `mod`, `match`, `pub`, `use`, `extern`, `export`, `unsafe`, `true`, `false`
- Integers, strings (`"..."` with `\\`, `\n`, `\t`, `\r`, `\"`), operators as in C-like subset

## 2. Types (core)
| Type | Notes |
|------|--------|
| `Int` | signed integer (native `long long`) |
| `Bool` | |
| `String` | UTF-8 byte string |
| `Unit` | void / `()` |
| `*T` / pointers | systems subset |
| structs, enums | named; enum variants may carry a payload type |
| arrays / buffers | fixed and growable (`buf_*` / `vec_*`) |

## 3. Declarations
```
pub? fn name(params) -> Type { body }
struct Name { fields }
enum Name { Variant, Variant(Type) }
mod name { ... }
extern fn name(...)->Type;
export fn ...
use "path.seal";
```

## 4. Statements & expressions
- `let` / `let mut`, assignment, `if`/`else`, `while`, `for`/`in`, `return`, `break`/`continue`
- `match` on enum-like / Result values (`Ok` / `Err` arms with bindings)
- Calls, field access, index, binary/unary ops, struct literals

## 5. Modules & packages
- Non-`pub` functions are **private to their defining file**
- `Seal.toml`: `name`, `version`, `entry`, `sources`, `deps`, `output`
- Path `deps` load other local packages/files

## 6. Memory
- Manual ownership for buffers: `buf_new` / `buf_free`
- No GC in the 3.5 core; see `docs/MEMORY.md`

## 7. FFI / ABI
- C backend emits C11; `export`/`extern` for link interop
- Struct layout matches straightforward C field order for exported types

## 8. Tooling
`sealc` commands: `run`, `check`, `compile`, `build`, `project {init,check,build,version}`, `test`, `fmt`, `repl`, `version`
