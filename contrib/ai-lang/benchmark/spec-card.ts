/**
 * Compact, prompt-friendly specification of the `ai` language (v0.1.1).
 * This is the "reference card" given to models in the benchmark so that
 * authoring quality measures the language, not unfamiliarity.
 */
export const AI_SPEC_CARD = `# The "ai" language (v0.1.1) — reference card

A small, statically typed language with C-like syntax. Files end in .ai.
Programs are transpiled to TypeScript and must pass a STRICT type check.

## Program structure
Top level allows only: import, struct, fn. Statements end with ";".

## Functions
fn name(param: Type, ...) -> ReturnType effect(effect1, effect2) { ... }
- effect(io) is REQUIRED if the body calls io::println / io::print.
- effect(infer) is REQUIRED if the body calls infer<T> (not needed for these tasks).
- main must be: fn main() -> Result<(), Error) { ... return Ok(()); } — do NOT write main for these tasks.

## Types
Int, Float, Bool, String, List<T>, Result<T, E>, Option<T>, T? (nullable), structs, () (unit).
- IMPORTANT: Int is a JavaScript number at runtime. Division "/" is REAL division,
  NOT integer division (7 / 2 is 3.5). There is NO % operator.
- There are NO comparison operators for ordering: no <, >, <=, >=. Only == and !=.

## Statements
let x: Int = 1;      // immutable binding (const) — cannot be reassigned
var x: Int = 1;      // mutable — can be reassigned
x = 2;               // assignment statement (only var bindings and struct fields)
if (cond) { ... } else { ... }
while (cond) { ... }
return expr;

## Operators
and, or, not          // keyword booleans (&& || ! are FORBIDDEN — compile error)
==, !=                 // equality only
+ - * /                // arithmetic (see the division note above)

## Structs and literals
struct Point { x: Int, y: Int, }     // trailing comma required
let p: Point = Point { x: 1, y: 2 }; // struct literal
p.x                                   // field access

## Errors / results
Ok(value), Err(value) construct Result values. Check with: if (r.ok) { ... r.value ... } else { ... r.error ... }

## Standard library (the ONLY functions available)
io::println(value);   // print a line
io::print(value);     // print without newline
There are NO other built-in functions: no Math, no string methods, no array
methods, no .length, no indexing. Everything must be done with loops and
arithmetic you write yourself.

## Compile errors
The compiler emits machine-readable JSON: { code: "AI00xx", message, location, expected, found, suggestion }.
Common codes: AI0013 (using && || !), AI0012 (bad assignment target), AI0021/AI0025 (missing effect).
`;
