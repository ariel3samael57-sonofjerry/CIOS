# Skynet language specification — v0.1

Skynet is the working systems language for CIOS. v0.1 is a small, readable
language with three safety defaults:

- There is no null. Every binding is initialized, and absence is an empty
  collection or an `Err`.
- Bindings are immutable unless declared with `mut`.
- Expected failures are `Result` values (`Ok` / `Err`), not unwinding
  exceptions.

The surface is deliberately small so a later compiler can lower it to C for
the freestanding CIOS kernel: braced blocks, semicolons, no implicit
conversions, and errors as data.

v0.1 is checked at run time by the tree-walking reference interpreter in
`skynet/`. A later compiler may reject a program earlier. It must not accept a
program this interpreter rejects, aside from the resource limits in
[Limits](#limits). Where this document is silent, that interpreter is the
behavior oracle.

Source files use the `.sky` extension and are UTF-8. A leading U+FEFF is
ignored. The entry point is the whole file: there is no required `main`.

## Lexical grammar

Whitespace is space, tab, carriage return, and line feed. A carriage return
followed by a line feed is one line break. Line and column are 1-based.
A column counts Unicode code points, and a tab counts as one column.
Newlines do not end statements.

```ebnf
identifier  ::= letter { letter | digit } ;
letter      ::= "A"…"Z" | "a"…"z" | "_" ;
digit       ::= "0"…"9" ;
integer     ::= digit { digit } ;
exponent    ::= ( "e" | "E" ) [ "+" | "-" ] digit { digit } ;
float       ::= digit { digit } "." digit { digit } [ exponent ]
              | digit { digit } exponent ;
string      ::= quote { string_char } quote ;
string_char ::= escape | any character except quote, backslash, or newline ;
escape      ::= backslash ( "n" | "t" | "r" | backslash | quote ) ;
comment     ::= "//" { any character except a newline }
              | "/*" { any character } "*/" ;
```

Notation: quotes are terminals, `{ x }` is zero or more, `[ x ]` is optional,
and `|` is a choice.

Keywords are not identifiers. They are case-sensitive:

```text
let mut fn return if else while for in true false
and or not import as break continue Ok Err
```

`ok` is an identifier. `Ok` is the result constructor.

A number immediately followed by a letter or `_` is a lexical error, so
`0x10` is not an integer plus a name. Leading zeros are decimal, never octal:
`010` is ten. There is no unary `+` and no power operator. `//` starts a
comment; integer division is the single `/`.

`/* */` comments do not nest. `//` inside a block comment, and `/*` inside a
line comment, are ordinary comment text. A block comment that reaches
end-of-file is unfinished input. A string that contains a raw newline, or that
reaches end-of-file, is an unterminated string. The only escapes are `\n`,
`\t`, `\r`, `\\`, and `\"`. Any other escape is an error.

Identifiers are ASCII. Other code points are allowed in strings and comments.
Outside those, an unexpected character is an error.

## Types and values

| Type | Values |
| --- | --- |
| `int` | Integers. The reference interpreter uses unbounded integers. |
| `float` | IEEE-754 binary64. A non-finite result is a fault. |
| `bool` | `true` or `false`, a distinct type from `int`. |
| `str` | Immutable UTF-8 text. `len` counts code points. |
| `list` | Ordered mutable collection. |
| `map` | Insertion-ordered mutable map. Keys are `int`, `bool`, or `str`. |
| `fn` | Function or builtin. |
| `result` | `Ok(value)` or `Err(message)` with a `str` message. |
| `unit` | The single value `()`, used when there is nothing to return. |
| `module` | A loaded file's exports. |

`bool` and `int` are different types. `true == 1` is a fault, and `true` is
not a valid list index. Map keys keep that distinction: `1` and `true` can
both be present.

Lists and maps are references. `let b = a` makes both names refer to the same
container. `+` on lists builds a new list that shares the elements. Rebinding
a name and mutating a container are different operations: container updates do
not require `mut`, and `mut` is what allows the name itself to be rebound.
Strings cannot be updated through an index.

Cyclic containers are equal to themselves. Their display uses `[...]` or
`{...}` for a back-edge so printing terminates.

### Display

`print` and `str` write a value in display form. A string's display form is
its contents. Every other value uses debug form:

- `int`: decimal, no leading zeros
- `float`: shortest round-trip decimal (Python `repr` in the reference interpreter)
- `bool`: `true` or `false`
- `str` inside another value: quoted, with `\\`, `\"`, `\n`, `\r`, and `\t` escaped
- `list`: `[a, b]`, elements in order, separated by `, `
- `map`: `{k: v, ...}` in insertion order
- `result`: `Ok(...)` or `Err(...)`
- `unit`: `()`
- `fn`: `<fn name>` or `<fn>`
- `module`: `<module stem>`

The REPL prints the debug form of an expression statement, so `"hi"` shows
the quotes. `print("hi")` writes `hi` and returns unit, which the REPL hides.

## Names and bindings

```ebnf
let ::= "let" [ "mut" ] identifier "=" expression ";" ;
```

`let` always has an initializer. The initializer is evaluated before the name
is bound, so `let x = x` sees an outer `x` or is an undefined-name fault.

A `let` name cannot be assigned. `let mut` can. Assignment looks up the name
in the lexical environment and updates that cell, including a `mut` cell
captured by a closure. Declaring the same name twice in one scope is a fault.
An inner block may shadow an outer name. Builtins live in the outer scope:
`let` may shadow one, and assigning to the builtin itself is a fault.

A name is resolved when it is evaluated, in the environment of the function
that mentions it. A binding is visible only after its declaration has run.
Declare a name before using it. A later compiler may reject
use-before-declaration statically; programs that already declare before use
stay valid.

Each `{ ... }` block is a scope. The block ends at `}`, with no semicolon
after it. A `{` that starts a statement is a block. A `{` inside an
expression is a map, so an empty map is `let m = {}`.

## Statements

Braces are required on `if`, `while`, `for`, and function bodies. A condition
must be a `bool`. There is no implicit truthiness.

```ebnf
if       ::= "if" expression block [ "else" ( if | block ) ] ;
while    ::= "while" expression block ;
for      ::= "for" identifier "in" expression block ;
break    ::= "break" ";" ;
continue ::= "continue" ";" ;
return   ::= "return" [ expression ] ";" ;
```

`else if` is an `if` in the `else` branch. `break` and `continue` apply to the
innermost loop and are syntax errors outside a loop, including inside a
function nested in a loop. `return` is a syntax error outside a function.
`return` with no expression returns unit. A function that finishes without
`return` returns unit.

`for name in iterable` evaluates the iterable once and walks a snapshot:

- a list yields its elements
- a string yields one-character strings
- a map yields its keys in insertion order

Anything else is a fault. Each iteration creates a fresh immutable binding for
`name`, scoped to that iteration. A closure created in the loop keeps that
iteration's value. The name does not exist after the loop unless an outer
binding already did, and the loop does not assign to that outer binding.

Pushing onto a list while iterating it does not extend the walk.

## Expressions

```ebnf
expression ::= or ;
or         ::= and { "or" and } ;
and        ::= not { "and" not } ;
not        ::= "not" not | comparison ;
comparison ::= sum [ ( "==" | "!=" | "<" | "<=" | ">" | ">=" ) sum ] ;
sum        ::= product { ( "+" | "-" ) product } ;
product    ::= unary { ( "*" | "/" | "%" ) unary } ;
unary      ::= "-" unary | postfix ;
postfix    ::= primary { call | index | member | try } ;
```

Precedence from tight to loose: postfix, unary `-`, `* / %`, `+ -`,
comparison, `not`, `and`, `or`. Comparison is not associative:
`1 < x < 3` is a syntax error. Write `(1 < x) and (x < 3)`.

`and` and `or` evaluate the left operand first, require a `bool`, and skip the
right operand when the result is already decided. They return a `bool`, not
the operand. `not` requires a `bool`.

`==` and `!=` require both sides to have the same type (functions and builtins
share `fn`). The result is:

- `int`, `float`, `bool`, `str`: the obvious value
- `list`: same length, then elements in order. A different length is `false`
  without comparing elements
- `map`: same number of entries and equal values for equal keys, ignoring order
- `result`: same tag, then the same payload rule. `Ok` versus `Err` is `false`
- `fn` and `module`: identity
- `unit`: always equal

Ordered comparisons (`<`, `<=`, `>`, `>=`) allow only `int`/`int`,
`float`/`float`, and `str`/`str` (code-point order). Comparing different types,
or ordering anything else, is a fault. Float equality is IEEE equality.

Arithmetic requires both operands to be `int`, or both to be `float`. There is
no mixed arithmetic and no conversion.

- `int / int` and `int % int` truncate toward zero, and
  `a == (a / b) * b + (a % b)`.
- `float / float` is IEEE division. `float % float` is the toward-zero
  remainder `a - b * trunc(a / b)`.
- Division or remainder by zero is a fault. A non-finite float result is a fault.
- `+` also concatenates `str` with `str`, and `list` with `list` (a new list).

Unary `-` accepts `int` or `float`.

Calls evaluate the callee, then the arguments from left to right. Only an `fn`
may be called. The argument count must match. User parameters are immutable
bindings in the function's scope; the body block is a nested scope and may
shadow them.

Indexing:

- `list[int]` returns the element. A negative or out-of-range index is a fault.
- `str[int]` returns a one-character string, with the same index rule.
- `map[key]` returns the value. A missing key is a fault. `get` is the
  fallible form and returns a `Result`.

`Ok(expr)` wraps any value. `Err(expr)` requires a `str`.

`?` is postfix. It is a syntax error outside a function. At run time the
operand must be a `result`. `Ok` unwraps. `Err` returns that result from the
current function, as if `return` had been used on it.

### Assignment

Assignment is a statement, not an expression.

```ebnf
expr_stmt     ::= expression ";" | assign_target "=" expression ";" ;
assign_target ::= identifier | assign_place "[" expression "]" ;
assign_place  ::= identifier
                | assign_place "[" expression "]"
                | assign_place "." identifier ;
```

A name target rebinds a `mut` binding. An index target updates a list or map.
The container and indexes are evaluated left to right, then the right-hand
side, then the container is written. The root may be a local name or a module
member, so `lib.items[0] = 1` updates the exported list. It does not rebind
any name. `lib.name = 1` and `f()[0] = 1` are syntax errors. Assigning through
a string index is a fault.

A duplicate key in a map literal or a later index assignment replaces the
earlier value. Keys are evaluated before values, left to right.

## Functions and closures

```ebnf
fn_decl ::= "fn" identifier "(" [ parameters ] ")" block ;
fn_expr ::= "fn" "(" [ parameters ] ")" block ;
parameters ::= identifier { "," identifier } [ "," ] ;
```

A `fn` whose next token is a name is a declaration. `fn (` is an expression.
Declarations are values of type `fn` and may recurse: the name is in scope for
the body, and free names are looked up when the function runs. An expression
bound with `let fact = fn(n) { ... fact(n - 1) ... }` can recurse for the same
reason, as long as `fact` has been initialized before the call.

A function keeps the environment it was created in. Calling it sees the
current value of each `mut` cell in that environment. Two different function
values are not equal, even when their source matches.

```sky
fn make_adder(n) {
    return fn(x) { return x + n; };
}
```

## Modules

```ebnf
import ::= "import" string [ "as" identifier ] ";" ;
```

`import` is allowed only at the top level of a file, and runs in source order.
The string is a file path. A relative path is resolved from the importing
file's directory (the process working directory, in the REPL). The file is
executed at most once per canonical path. Its exports are the bindings that
file declared at top level, not the builtins. Reading `module.name` sees the
current value of that binding.

The local name is the `as` alias, or the file stem when that stem is an
identifier and not a keyword. `import "my-lib.sky"` is rejected before the
file runs; write `import "my-lib.sky" as my_lib`. A missing file, a file that
is not UTF-8, and a cycle are faults. A cycle is reported at the import that
re-enters a file already being loaded.

Only modules have `.` members in v0.1. There are no methods.

## Errors

Faults stop the program. They are bugs: a type mismatch, an unknown name, a
bad index, division by zero, a failed `assert`, a failed `unwrap`. The
interpreter reports:

```text
error: <message> at <file>:<line>:<column>
```

The column is the start of the token that best explains the fault. A resource
fault that is not tied to a token names the file only. Diagnostics name the
problem in plain language, for example `cannot assign to immutable binding 'x'`,
`undefined name 'x'`, `division by zero`, and
`name 'x' is already defined in this scope`.

Expected failure is a value:

```sky
fn divide(a, b) {
    if b == 0 {
        return Err("division by zero");
    }
    return Ok(a / b);
}
```

`is_ok`, `is_err`, `unwrap`, and `unwrap_err` inspect a result. `unwrap` of an
`Err`, and `unwrap_err` of an `Ok`, are faults. `get(map, key)` returns
`Ok(value)` or `Err("missing key " + debug(key))` and does not fault on a
missing key. A key of a bad type is still a fault.

`assert(condition)` and `assert(condition, message)` fault when the condition
is false. The condition must be a `bool`, and the message must be a `str`.

## Builtins

These names exist in every file and in the REPL. They are not imported.

| Builtin | Meaning |
| --- | --- |
| `print(...)` | Write the display form of each argument, separated by one space, then a newline. Returns unit. |
| `str(value)` | Display form as a `str`. |
| `int(value)` | `int` unchanged; finite `float` truncated toward zero; `str` of an optional sign and digits. |
| `float(value)` | Finite `float` unchanged; `int` or a float literal in a `str`, when the result is finite. |
| `len(value)` | Length of a `str`, `list`, or `map`. |
| `push(list, value)` | Append to the list. Returns unit. |
| `pop(list)` | Remove and return the last element. An empty list is a fault. |
| `keys(map)` | A new list of the keys, in insertion order. |
| `has(map, key)` | `true` when the key is present. |
| `get(map, key)` | `Ok(value)` or `Err` with a missing-key message. |
| `range(stop)` | The list `[0, stop)`. |
| `range(start, stop)` | The list `[start, stop)`. A reversed span is empty. |
| `typeof(value)` | `"int"`, `"float"`, `"bool"`, `"str"`, `"list"`, `"map"`, `"fn"`, `"result"`, `"unit"`, or `"module"`. |
| `is_ok(result)`, `is_err(result)` | Tag tests. |
| `unwrap(result)`, `unwrap_err(result)` | Payload, or a fault on the wrong tag. |
| `assert(condition)`, `assert(condition, message)` | Fault when the condition is false. |

`range` arguments must be `int`. The reference interpreter rejects a span of
more than 1,000,000 elements.

## Program grammar

```ebnf
program       ::= { import | statement } ;
statement     ::= let | fn_decl | return | if | while | for
                | break | continue | block | expr_stmt ;
expr_stmt     ::= expression ";" | assign_target "=" expression ";" ;
assign_target ::= identifier | assign_place "[" expression "]" ;
assign_place  ::= identifier
                | assign_place "[" expression "]"
                | assign_place "." identifier ;
block         ::= "{" { statement } "}" ;
arguments     ::= expression { "," expression } [ "," ] ;
primary       ::= integer | float | string | "true" | "false"
                | identifier | list | map | fn_expr
                | "Ok" "(" expression ")" | "Err" "(" expression ")"
                | "(" ")" | "(" expression ")" ;
list          ::= "[" [ expression { "," expression } [ "," ] ] "]" ;
map           ::= "{" [ entry { "," entry } [ "," ] ] "}" ;
entry         ::= expression ":" expression ;
call          ::= "(" [ arguments ] ")" ;
index         ::= "[" expression "]" ;
member        ::= "." identifier ;
try           ::= "?" ;
```

`import`, `let`, `fn_decl`, `return`, `if`, `while`, `for`, `break`,
`continue`, and the expression forms are defined above. A postfix operator is
`call`, `index`, `member`, or `try`, and they associate left to right.
Trailing commas are allowed in parameters, arguments, lists, and maps.

## CLI and REPL

```text
python -m skynet [file.sky]
```

- No argument starts a REPL. `>> ` is the prompt, and `.. ` continues an
  unfinished statement (unclosed delimiter, unfinished comment, or a statement
  that still expects a token). A finished expression statement prints its
  debug form. Unit is not printed. Bindings persist. A fault prints the
  diagnostic and stays in the REPL. End of input on an empty line exits 0.
- A file runs until a fault or the end. Exit `0` on success, `1` on a
  language fault (including invalid UTF-8), and `2` on usage such as a missing
  file or an extra argument.
- `-h` and `--help` print usage and exit `0`.
- `print` writes to standard output. Diagnostics go to standard error.

From this directory the package is on the path. From the repository root,
set `PYTHONPATH=lang/skynet`.

## Limits

The reference interpreter does not model the future C backend's integer width.
Portable programs should stay inside signed 64-bit range; that backend will
treat overflow as a fault. `range` is capped at 1,000,000 elements here.
Recursion is bounded by the host stack (`recursion limit exceeded`).

Not in v0.1: classes, methods, generics, static types, pattern matching,
concurrency, pointers, string interpolation, a package manager, and exceptions
that unwind. There is no `null`.

## Toward C

The same rules are what a C backend can lower without a hidden runtime
convention: `int`, `float`, and `bool` as boxed values in a tagged union;
strings, lists, maps, functions, and results as explicit values; `Result`
as a struct instead of `setjmp`; imports as files. The C backend (v2)
already lowers the full language this way for the freestanding kernel,
with runtime faults trapping through a host hook instead of raising.
The planned path from here is a bytecode VM, then a self-hosted
compiler. See `README.md`.
