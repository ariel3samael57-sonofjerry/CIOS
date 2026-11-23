# SEAL language tour (3.5.0)

SEAL is a small systems language: C-like syntax, manual memory, a
tree-walking interpreter (`sealc run`) and a C backend
(`sealc compile`) that emits C11 and links it with gcc/clang. One
source file can run under either backend; the native backend refuses
— with a clear error, never silent wrong code — the constructs it
cannot compile correctly. See `docs/FEATURE_MATRIX.md` for exactly
which constructs those are.

## Hello

```seal
fn main() -> Unit {
    print("Hello, SEAL");
}
```

```sh
python3 sealc.py run hello.seal      # interpreter
python3 sealc.py compile hello.seal -o hello --release
./hello
```

## Lexical rules

- `//` line comments. There are no block comments.
- Identifiers: `[A-Za-z_][A-Za-z0-9_]*`.
- Keywords: `fn`, `let`, `mut`, `return`, `if`, `else`, `while`, `for`,
  `in`, `break`, `continue`, `struct`, `enum`, `mod`, `match`, `pub`,
  `use`, `extern`, `export`, `unsafe`, `true`, `false`.
- Integers (`42`; negatives via unary `-`); strings `"..."` with `\\`,
  `\n`, `\t`, `\r`, `\"` escapes. Unterminated strings and unsupported
  escapes are compile errors.
- Braces are required for `if`/`while`/`for` bodies.
- `true` and `false` are boolean literals and parse as expressions
  in any position (`print(true);`, `let b = false;`,
  `if true { ... }`, `return true;`, `!true`, `true && false`, ...).
  Boolean values also come from comparisons (`1 == 1`), boolean
  builtins (`str_contains`, `map_has`, ...), and `!`/`&&`/`||`.

## Types

| Type | Notes |
|------|-------|
| `Int` | signed integer; native `long long` |
| `i8`, `i16`, `i32`, `i64`, `isize` | fixed-width integers |
| `u8`, `u16`, `u32`, `u64`, `usize` | unsigned integers |
| `Bool` | boolean; literals `true`/`false`, comparisons, and boolean builtins |
| `String` | UTF-8 byte string |
| `Unit` | void / `()` |
| `Array` | fixed array, e.g. `[1, 2, 3]` |
| `*T` | pointer to `T` (`*u8`, `**i32`, ...) |
| `Ptr` | untyped pointer (`void*`) |
| structs / enums | named; enum variants may carry a payload type |
| `Result` | `Ok`/`Err` values from `try_*` builtins; match on them |
| `Any` | checker escape hatch for untyped values |

Type annotations are required on function parameters and return
types. `let` bindings infer their type from the initializer.

## Declarations

```seal
fn add(a: Int, b: Int) -> Int { return a + b; }
pub fn helper(x: Int) -> Int { return x * 2; }   // visible across files
export fn add_c(a: Int, b: Int) -> Int { return a + b; }  // visible to C hosts
extern fn puts(s: String) -> i32;                 // libc FFI declaration

struct Point { x: Int, y: Int }
enum Option { Some(Int), None }

mod math { ... }      // module block (see docs/MODULES.md)
use "libutil.seal";   // load another file (see docs/MODULES.md)
```

Functions may be nested inside other functions, and a function name
can be used as a value (`let f = add;`, then `f(1, 2)`).

## Statements

- `let x = expr;` / `let mut x = expr;` — bindings are immutable by
  default; reassignment requires `mut` (checked).
- Assignment: `x = ...;`, `a[i] = ...;`, `p.field = ...;`
- `if cond { ... } else { ... }`, `while cond { ... }`
- `for i in 0..5 { ... }` — ranges; `for x in [1, 2] { ... }` — array
  literals. Iterating a named array works in the interpreter; the
  native backend rejects it (see `FEATURE_MATRIX.md`).
- `return expr;`, `break;`, `continue;`
- `print(expr);` — prints `Int`, `Bool`, `String`, or `()`.
- `match` on `Result`/enum values with `Ok(v)` / `Err(e)` arms and
  optional payload bindings. Non-exhaustive matches are a runtime
  error in the interpreter; the native backend supports `Ok`/`Err`
  arms only.
- `unsafe { ... }` — a block for pointer-heavy code. It adds no checks
  and removes none; it documents intent.

## Expressions

Calls, method calls (`obj.method(args)` calls `method(obj, args)`),
field access (`p.x`), indexing (`a[i]`), tuple indexing (`t.0`),
struct literals (`Point { x: 1, y: 2 }`), enum construction
(`Option.Some(5)`), ranges (`0..5`), unary `! - ~ * &`, and C-like
binary operators (`+ - * / %`, comparisons, `&& ||`, bitwise
`& | ^ << >>`).

`+` is string concatenation when both sides are `String` and integer
addition otherwise; mixing the two is a check error.

## Result discipline

Fallible operations return `Result` values instead of aborting —
match them (see `docs/ERRORS.md`):

```seal
fn main() -> Unit {
    let r = try_read_to_string("notes.txt");
    match r {
        Ok(data) => { print(data); }
        Err(e) => { print(e); }
    }
}
```

## Memory

Manual, C-like: whoever allocates frees. `buf_new(n)` / `buf_free(b)`
for growable buffers; double free and use-after-free are runtime
errors in the interpreter. See `docs/MEMORY.md`.

## Errors

Compile and check errors print as `path:line:col: error: message`
when a location is known, sometimes with a `hint:` line. Runtime
failures list the interpreter call stack (`in fn_name`). The compiler
exits non-zero and never prints a Python traceback for Seal errors.

## Tooling

`sealc` subcommands: `run`, `check`, `tokens`, `compile`, `build`,
`project {init, check, build, version}`, `pkg {init, add, lock,
status}`, `test`, `fmt`, `repl`, `lsp`, `debug`, `version`. Run
`python3 sealc.py --help` for flags.

See `docs/SPEC.md` for the normative core spec, `docs/STD.md` for the
stdlib and builtins, and `docs/TUTORIALS.md` for walkthroughs.
