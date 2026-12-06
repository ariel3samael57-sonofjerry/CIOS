# AI lang: units-of-measure extension, design note

<!-- queue job #2713. Written by Grok direct from the source on main: contrib/ai-lang/SPEC.md (v1.1.0), grammar.ebnf, src/parser.ts (parseType), src/transpiler.ts (typeOf, typesCompatible, isAssignable, checkExpr, type emission) and src/errors.ts. Design only; nothing here is implemented yet. Related code job: #2687 (unit annotation for numeric literals). -->

The goal is to let `aic` reject physically wrong arithmetic (adding metres to seconds, passing a speed where a force is expected) at compile time, with no change to the generated TypeScript at run time. The design reuses machinery that already exists, so the first slice is small.

## 1. What the type system has today

- Primitives `Int`, `Float`, `Bool`, `String`, unit type `()`; generics `List<T>`, `Result<T, E>`, `Option<T>`; nullable `T?`; structs. No implicit conversions (SPEC section 3).
- A type is `TypeExpr { name, args, nullable }`. `parseType` reads an identifier, then an optional `<T, ...>` list of nested types, then `?`.
- `typesCompatible` already compares `args` element by element. `Float<A>` and `Float<B>` would therefore already be different types if `args` carried units.
- `typeOf` on a numeric literal gives `Int` or `Float` from whether the text has a `.`. On a binary `+ - * /` it returns the left type when both sides have the same name, else `undefined` ("let tsc decide").
- `checkExpr` rejects Int/Float mixing with `AI0032`; anything it cannot type is left to `tsc` (strict mode, `AI0030`).
- Emission maps both `Int` and `Float` to TS `number`.

There is a generic draft at `docs/queue/draft-spec-for-dimensional-units-in-ai-l.md` (job #1516). It targets a `cios-cc` compiler and a kernel registry that do not exist. This note replaces it with a design that fits `aic`.

## 2. Surface syntax

1. **Unit declarations** (new top-level item, new keyword `unit`):
   - base: `unit m;` `unit s;` `unit kg;` `unit usd;`
   - derived: `unit N = kg * m / s ^ 2;` `unit mps = m / s;`
   Exponents are small integers. Unit names should share the struct/function namespace, with a clash reported as `AI0034` like duplicate structs. Adding `unit` as a keyword breaks any program that uses `unit` as an identifier; no `.ai` file under contrib/ai-lang on main does.
2. **Quantity types** reuse the generic slot: `Float<m>`, `Float<mps>`, `Int<usd>`. Plain `Float` stays dimensionless, so every existing program keeps its meaning. Only `Int` and `Float` accept a unit argument; `List<Float<m>>` and `Float<m>?` compose as usual.
3. **Literals** (the part #2687 implements): a literal takes the unit of the slot it flows into. `let d: Float<m> = 3.0;` is valid, `let d: Float<m> = t;` with `t: Float<s>` is not. A literal used alone in arithmetic is dimensionless: `d * 2.0` keeps `m`, `d + 2.0` is an error. An explicit form for expressions with no expected type is `3.0 as Float<m>` (`as` is already reserved: the lexer emits an `AS` token, but no parser rule uses it yet).

## 3. Checking rules

A unit is stored as a normalised map from base unit to non-zero integer exponent (dimensionless = empty map). Derived names are expanded when the type is resolved, so `Float<N>` and `Float<kg * m / s ^ 2>` written via another alias compare equal.

| Expression | Rule |
|---|---|
| `a + b`, `a - b` | same numeric name, equal unit maps; result keeps it |
| `a * b` | exponents add |
| `a / b` | exponents subtract (`Int<usd> / Int<usd>` is dimensionless `Int`) |
| `-a` | unit unchanged |
| `a == b`, `a != b` | equal unit maps; result `Bool` (`<` and `>` are not parsed as operators today; when they are added, the same rule applies) |
| assignment, argument, return, struct field | `isAssignable` with unit maps compared exactly |

Changes in `transpiler.ts`:

1. `typeOf` for `*` and `/` must compute the combined unit instead of returning the left type. Today `typeOf(a * b)` returns `lt`; with units that would type `m * s` as `m`.
2. `typesCompatible` compares the normalised unit map instead of raw `args` for `Int`/`Float`.
3. `describeType` prints units in a fixed order (`Float<kg*m/s^2>`), so messages are stable for tests.
4. A unit mismatch gets a new code `AI0035` with expected and actual units in `detail`. Keeping it apart from `AI0032` lets tooling tell "wrong unit" from "Int vs Float".

Unknown types still pass (`Unknown`, `undefined`): the checker only rejects what it can prove.

## 4. Emission and run time

Units are erased: `Float<m>` emits as `number`, `3.0 as Float<m>` emits `3.0`. No runtime tags, no extra cost, and the TS that `tsc` checks is unchanged. The build manifest (SPEC section 7) can list declared units in a new `units` key so other tools can read them.

`infer<T>` schemas (SPEC section 5): a `Float<m>` field stays `type: number` in JSON Schema; the unit name can go into the field `description` so the provider sees it. Validation does not change.

## 5. Out of scope for the first slice

- Unit conversion. `km` to `m` needs a scale factor; that is a later `unit km = 1000 * m;` form plus an explicit `convert` call. Until then, mixing them is a compile error, which is the safe default.
- Non-integer exponents, offset units (degrees Celsius), and generic unit parameters on functions (`fn f<U>(x: Float<U>)`).
- Currency rates. Exchange rates change at run time, so they cannot be compile-time conversions.

## 6. Suggested job split

1. Parser: `unit` declarations and `as` casts on numeric expressions; tests for syntax errors.
2. Checker: unit maps, rules in part 3, `AI0035`, then literal adoption (#2687).
3. Docs: SPEC section 3 and the error table. Also fix a mismatch found while reading: SPEC section 2 lists `<` and `>` as operators, but `parseCompare` only accepts `==` and `!=` (as does `grammar.ebnf`, which is still headed v0.1.1).
4. Manifest `units` key and `infer` schema descriptions.
