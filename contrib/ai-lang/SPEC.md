# ai Language Specification — v1.1.0

## 1. File & Naming

- Source files: `.ai` (primary), `.ail` (accepted alias)
- Compiler: `aic`
- Namespace: `ai::`

## 2. Lexical Structure

### Keywords

fn struct let var return if else while for in true false null Ok Err Some None infer effect import as pub and or not

### Operators

- `==`, `!=`, `=`, `+`, `-`, `*`, `/`, `<`, `>`, `?`, `->`, `::`, `.`, `,`, `;`, `:`, `(`, `)`, `{`, `}`, `[`, `]`, `^` (only inside a dimension annotation)
- Symbolic `&&`, `||`, `!` are **forbidden**; use `and`, `or`, `not` (error `AI0013`).

### Assignment

- Assignment is a **statement**, never an expression: `x = 2;`
- Only `var` variables and struct fields are valid targets. `let` bindings are immutable (reassignment of a `let` fails type checking); assigning to a non-lvalue is error `AI0012`.

## 3. Types

- Primitives: `Int`, `Float`, `Bool`, `String`
- `Int` and `Float` are distinct types. Mixing them is error `AI0032`: arithmetic, comparison, assignment, arguments, and returns must match exactly. `Int / Int` is integer division (truncates toward zero); `Float / Float` keeps the fraction.
- Dimensions: `Int` and `Float` may carry a unit annotation, `Float[m/s^2]`, `Int[kg*m]`, `Float[1/s]`. A unit is a name, `name^n` (integer `n`, may be negative) or `1`; `*` and `/` combine them left to right, so `m/s*s` is `m`, and `m/m` is plain dimensionless `Float`. Rules (error `AI0032` on a violation, `AI0035` on a bad annotation):
  - `a + b`, `a - b`, assignment, arguments, returns, struct fields and `==` need identical dimensions;
  - `a * b` adds the exponents and `a / b` subtracts them: `Float[m] / Float[s]` is `Float[m/s]`;
  - a bare numeric literal (`3.0`, `-2.5`, and a list literal of them) adapts to any dimension, so `let d: Float[m] = 0.0;` and `d + 1.0` are fine, while a plain `Float` variable never flows into a `Float[m]` slot;
  - dimensions are erased in the generated TypeScript (still plain `number`); only the aic checker enforces them.
  - Only `Int` and `Float` take annotations (`String[m]` is `AI0035`).
- Unit type: `()` — the return type of functions that produce no value
- Generics: `List<T>`, `Result<T, E>`, `Option<T>`
- Nullable: `T?`
- Structs: `struct Name { field: Type, ... }`
- Struct literals: `Name { field: expr, ... }` — unknown fields are error `AI0024`
- List literals: `[1, 2, 3]` — all elements must have the same type
- `for`/`in`: `for (x in xs) { ... }` iterates a `List<T>`, binding `x: T` (immutable, scoped to the loop body). Iterating a non-List is error `AI0031`.
- No implicit conversions.

## 4. Functions

```
fn name(param: Type, ...) -> ReturnType effect(effect1, effect2) { ... }
```

- `effect(infer)` required if the body calls `infer` — directly, transitively through calls to other user functions, or in an `if`/`while` condition (error `AI0021` otherwise).
- `effect(io)` required if the body calls `io::println` / `io::print` — same transitivity rules (error `AI0025` otherwise).
- Effect names may be reserved words (`infer` is both a keyword and an effect).
- Standard library (v0.1): `io::println(x)`, `io::print(x)` (also reachable as `std::io::...`). Unknown stdlib functions are error `AI0023`.

## 5. `infer<T>`

```
let x: T = infer<T>(prompt: "...");
```

- `T` must be a struct defined in the same module (error `AI0020` otherwise).
- The compiler derives a JSON Schema from `T` and embeds it in the emitted TS.
  - Nested struct fields are resolved to their full schemas (not unrestricted objects).
  - `Result` fields and recursive structs are rejected (`AI0026`).
- **Nullable fields are required** in the derived schema: `T?` means "present, may be null", never "may be absent".
- Runtime contract — `infer<T>` **returns a `Result` and never throws**:
  - provider call (`AI_API_KEY`/`AI_URL`/`AI_MODEL` env vars)
  - response validated against the derived schema; one retry on failure
  - typed failure codes: `AI0100` (no provider configured), `AI0101` (schema validation failed), `AI0102` (provider request failed)
- `AIError` (the standard inference-error type: `{ code, message, detail? }`) is provided by the runtime shim.

## 6. Error Codes

| Code | Meaning |
|---|---|
| AI0001 | Unexpected token |
| AI0002 | Unterminated string |
| AI0003 | Invalid number literal |
| AI0010 | Expected type annotation |
| AI0011 | Nullable without `?` |
| AI0012 | Invalid assignment target |
| AI0013 | Symbolic logical operator used |
| AI0020 | `infer<T>` target is not a struct |
| AI0021 | `infer` without `effect(infer)` |
| AI0022 | Unknown effect name |
| AI0023 | Unknown stdlib function |
| AI0024 | Struct literal names no/unknown field |
| AI0025 | `io::` call without `effect(io)` |
| AI0026 | `infer<T>` schema cannot express a type |
| AI0027 | Invalid `main` signature |
| AI0030 | Generated TypeScript failed type checking |
| AI0031 | `for`/`in` iterable is not a `List` |
| AI0032 | Type mismatch (includes Int/Float mixing — no implicit conversions) |
| AI0033 | Module not found (including circular imports and unknown `std::` modules) |
| AI0034 | Duplicate definition (same struct/function name in two modules) |
| AI0035 | Invalid dimension annotation (`String[m]`, `Float[]`, `Float[m^x]`) |
| AI0099 | Internal compiler error |

## 7. Build Manifest

Every compile emits `{filename}.ai.build.json` with:
- `ai_version`, `source`, `source_hash`
- `infer_calls` (fn, schema, schema_definition, prompt_template)
- `effects`
- `unsafe_blocks`

## 8. Entry Point

`main` must be declared as `fn main() -> Result<(), Error>` (or `Result<(), AIError>`) with zero parameters; anything else is error `AI0027`. When present, the generated JS invokes `main()` and maps an `Err` return to a non-zero exit with the error printed as JSON.

## 9. Type Checking

`aic` invokes the TypeScript compiler API (strict mode) on the generated `.ts`. Type errors fail the build with `AI0030`. This is what enforces immutability (`let` → `const`), non-nullability, and correct `Result` handling at compile time.

Before emission, `aic` also runs its own static checker over each function (scoped type inference): it enforces the `Int`/`Float` split, dimension annotations (`Float[m/s]`), assignment/argument/return/field type agreement, `Bool` conditions, and the no-implicit-conversion rule, failing with `AI0032` on the first provable mismatch. Anything it cannot determine statically is left to `tsc`.

Caveats: `Int` and `Float` both map to `number` in the generated TypeScript (the split is enforced by the aic checker, not by the TS types); `Error`/`AIError` are shim types rather than language-declared structs.

## 10. Modules and Project Builds

- `import foo;` loads `foo.ai` from the importing file's directory; `import foo::bar;` loads `foo/bar.ai`. Imports resolve transitively.
- `import std::io;` is the built-in stdlib (no file). Unknown `std::` modules are error `AI0033`.
- `aic build <entry.ai>` loads the entry file plus all transitive imports and checks them together as one program: cross-file calls, struct references, and effect propagation all work. The build manifest lists every module in `modules`.
- A project is one namespace: a struct or function name defined in two modules is error `AI0034`. Circular imports are error `AI0033`.
- `aic <file.ai>` (single-file mode) checks one file standalone and warns when the file has local imports; use `aic build` for multi-file projects.

## 11. Hygienic Macros and Gradual Boundary Contracts (design)

Status: design only. Nothing in this section is implemented yet; it fixes the behavior a later implementation must meet.

### 11.1 Syntax-object macros

- A macro is declared with `macro name(params) { ... }` and receives and returns syntax objects, not text. A syntax object is a token tree plus a source span (`file`, `line`, `col`, `len`) and a *scope set*.
- Each expansion step adds a fresh scope to every identifier the macro introduces. Name resolution compares scope sets, so an identifier introduced by a macro can only bind to definitions visible at the macro's definition site, and user identifiers passed in as arguments keep only their call-site scopes.
- Result: a macro-introduced `let tmp = ...` can never capture or shadow a user binding named `tmp`, and a user's `tmp` can never capture the macro's helper. Deliberate capture requires an explicit `unhygienic(ident)` form, which the checker reports as a warning.
- Expansion runs before type checking and is bounded (default depth 64); exceeding the bound is a compile error that names the macro and its call site.

### 11.2 Expansion provenance

- Every node produced by expansion carries a provenance chain: the call-site span, the macro name, and the span inside the macro body that produced it.
- All diagnostics (type errors, effect errors, boundary violations) report the user's call-site span first, then the chain ("in expansion of `retry!` at main.ai:12:5, from retry.ai:3:9").
- The build manifest (section 7) gains a `macro_expansions` list: macro name, call-site span, and a hash of the expanded output, so a build can be audited without re-expanding.

### 11.3 Effects in generated code

- A macro declares the effects its expansion may introduce: `macro log_call(e) effect(io) { ... }`.
- The checker verifies the expanded code against that declaration. An expansion that performs an undeclared effect is an error at the macro definition, not at each call site.
- The calling function must still declare every effect its expanded body uses (the existing `effect(io)` rule, error `AI0025`); macros cannot smuggle effects past it.

### 11.4 Typed/untyped boundary contracts

- A module may opt out of static typing with `#![untyped]`. Values crossing between typed and untyped modules pass through a generated runtime contract derived from the typed side's signature.
- Contracts check shape at the boundary: primitive type tags, struct fields, `List` element types (checked on access, not eagerly copied), and `Result` variants. Function values get wrapped so arguments and results are checked on every call.
- A violation produces a structured error with blame: `{ code, contract, expected, actual, blamed: "caller" | "callee", blamed_module, span }`. If an untyped caller passes a bad argument, the caller is blamed; if an untyped callee returns a bad value to typed code, the callee is blamed.
- Typed-to-typed calls never get contracts. Static checking already covers them, so the runtime cost applies only at real boundaries.

### 11.5 Required tests

1. Hygiene: a macro that introduces `tmp` and is expanded where the user has `tmp` in scope leaves the user's binding unchanged (fixture asserts the user's value), and the reverse capture also fails to resolve.
2. Provenance: a type error inside a macro expansion is reported at the user's call-site span, with the macro-body span in the trace (golden diagnostic file).
3. Effects: an expansion that performs `io` without `effect(io)` on the macro fails, with the error pointing at the macro definition.
4. Boundary: an untyped module passing a `String` where typed code expects `Int` yields a structured error naming the caller as the violating side. A typed function receiving a bad return value from an untyped callee names the callee.
5. No-cost path: a typed-to-typed call emits no contract wrapper (checked in generated output).

New error codes for these rules will be assigned in section 6 when they are implemented.

## 12. Multiple Dispatch and Type-Stability Diagnostics (design)

Status: design only. Nothing in this section is implemented yet; it fixes the behavior a later implementation must meet.

### 12.1 Multiple dispatch

- A generic function has one name and several methods: `fn add(a: Quantity<m>, b: Quantity<m>) -> Quantity<m>` and `fn add(a: Tensor<Float>, b: Tensor<Float>) -> Tensor<Float>` are two methods of `add`.
- A call resolves on the full argument signature: every argument type takes part, not only the first. The most specific applicable method wins; method A is more specific than B if every parameter type of A is a subtype of, or equal to, the matching parameter of B.
- Methods may be added from any module. Resolution is decided at compile time whenever argument types are known; otherwise it falls back to a runtime lookup that is reported in the diagnostics below.
- If two methods are applicable and neither is more specific, the call is ambiguous. That is a compile error with a named diagnostic that lists both methods and the call site, never a silent pick by source order.
- Quantity methods dispatch on the unit as part of the type, so `add(Quantity<m>, Quantity<s>)` finds no method and reports a no-method error with the closest candidates.

### 12.2 Type-stability warnings

- A function is type-stable when the type of its result is fully determined by the types of its arguments. A kernel is a function marked `#[kernel]`, intended for hot numeric loops.
- For each kernel the checker infers a result type per call signature. If a branch can return `Int` and another `Float`, or a local variable changes type, the kernel is flagged unstable with the first offending span and the two types.
- Unstable kernels are a warning by default and an error under `#[kernel(strict)]`. The warning never changes behavior.

### 12.3 Allocation budget

- `#[kernel(alloc = N)]` declares that one call may allocate at most `N` heap objects (default 0 for kernels).
- The checker counts allocation sites it can see: list and tensor construction, string building, closure capture, and boxing caused by an unstable type. A site inside a loop counts as unbounded.
- `aic check --alloc-report` prints one line per kernel: name, declared budget, counted sites, and each site's span. A kernel over budget is an error that names the site pushing it over.
- The report also lists dispatch resolved at runtime inside kernels, since each one allocates a lookup.

### 12.4 Required tests

1. Dispatch: a fixture with quantity and tensor methods of one name resolves each call to the method matching its full signature.
2. Instability: an intentionally unstable kernel (returns `Int` on one branch and `Float` on another) is flagged with both types and a span.
3. Budget: a stable kernel with `alloc = 0` passes `--alloc-report` with 0 counted sites; the same kernel with a list literal added fails and names that site.
4. Ambiguity: two equally specific methods applicable to one call give the named ambiguity diagnostic listing both.

New error codes for these rules will be assigned in section 6 when they are implemented.
