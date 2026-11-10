# A Tour of Reptilian (v0.8)

This is a walkthrough of every feature in Reptilian as of v0.8.

    rept run  file.rep        # interpreter
    rept check file.rep       # types + borrow + manual-memory checks
    rept build file.rep -o x  # native executable (typed subset only)

---

## Hello, world

```reptilian
print("hello, reptilian")
```

`print` accepts any value. It is a native builtin: typed code calls
the C shim, untyped code uses the interpreter's `Debug` path.

---

## Values

```reptilian
let x   = 42           # Int
let y   = 3.14         # Float
let s   = "hello"      # Str
let ok  = true         # Bool
let n   = nil          # Nil
let xs  = [1, 2, 3]    # List
let m   = {"a": 1}     # Map
```

`let` bindings infer their type from the initializer. See "Type
inference" below.

---

## Variables and assignment

```reptilian
let counter = 0
counter = counter + 1
print(counter)         # 1
```

---

## Functions

```reptilian
fn add(a, b) {
    a + b
}

print(add(2, 3))       # 5
```

Functions return the value of their last expression. `return expr`
exits early. In v0.8, functions no longer need annotations:

```reptilian
fn fib(n) {
    if n < 2 { n } else { fib(n - 1) + fib(n - 2) }
}
```

The checker infers `fn fib(n: Int) -> Int`. `rept check` prints the
inferred signature.

---

## Closures

```reptilian
fn make_adder(n) {
    fn add(x) { x + n }
    add
}

let add5 = make_adder(5)
print(add5(10))        # 15
```

Anonymous closures:

```reptilian
let double = fn(x) { x * 2 }
print(double(7))       # 14
```

---

## Control flow

```reptilian
if x > 0 { print("positive") }
else if x < 0 { print("negative") }
else { print("zero") }

while i < 5 { i = i + 1 }

for j in 0..5  { print(j) }
for j in 0..=5 { print(j) }
```

`..` is exclusive; `..=` is inclusive.

---

## Structs

```reptilian
struct Point {
    x: Int,
    y: Int
}

let p = Point { x: 3, y: 4 }
print(p.x)             # 3
p.x = 10
```

---

## Methods

```reptilian
struct Point {
    x: Int,
    y: Int
}

fn Point::sum(self) -> Int {
    self.x + self.y
}

let p = Point { x: 3, y: 4 }
print(p.sum())         # 7
```

---

## Field moves

```reptilian
struct Pair {
    a: Int,
    b: Int
}

let p = Pair { a: 1, b: 2 }
let a = move p.a
print(p.b)             # 2
```

---

## Ownership and borrows

```reptilian
fn total(xs: &List) -> Int {
    let s = 0
    for x in xs { s = s + x }
    s
}

let xs = [1, 2, 3, 4]
print(total(&xs))
print(total(&xs))
print(xs)
```

Non-lexical lifetimes let a borrow end at its last use:

```reptilian
let x = [1, 2, 3]
let r = &x
print(r)
let y = move x
```

Mutable borrows write through:

```reptilian
fn bump(v: &mut Int) { *v = *v + 1 }
let n = 0
bump(&mut n)
print(n)               # 1
```

Shared handles cross agent boundaries:

```reptilian
let c = shared(spawn Counter())
c ! Inc(5)
```

---

## Manual memory

```reptilian
fn main() {
    manual {
        let p = alloc(64)
        print(p)
        free(p)
    }
}
```

`rept check` verifies every `alloc` has a matching `free` on every
control-flow path. In v0.8, `manual { ... }` also compiles to native
`malloc` / `free`.

```reptilian
# leaks
fn main() {
    manual {
        let p = alloc(64)
    }
}
```

    $ rept check --strict leak.rep
    manual error: leaked allocation: p
    error: check failed

---

## Type inference

`let` bindings infer from their initializer:

```reptilian
let x  = 1 + 2
let y  = 3.14 * 2.0
let s  = "hello" + " world"
let ok = x > 0
let xs = [1, 2, 3]
```

Functions infer too:

```reptilian
fn add(a, b) { a + b }
fn double(x) { x * 2 }
```

`rept check` prints the inferred signatures:

    type coverage: 100% (N/N)
      let x: Int
      fn add: Fn { params: [Int, Int], ret: Int }
      fn double: Fn { params: [Int], ret: Int }

Annotations are assertions:

```reptilian
let n: Int = 5           # OK
let m: Int = "hello"     # error: annotated Int, initializer Str
```

Full Hindley–Milner over function bodies is v0.9.

---

## Generics

```reptilian
struct Box<T> {
    value: T
}

fn unwrap<T>(b: Box<T>) -> T {
    b.value
}

let b = Box { value: 42 }
print(unwrap(b))         # 42
```

---

## Agents

```reptilian
agent Counter {
    state = 0

    on Inc(n)     { state = state + n }
    on Get(reply) { reply.send(state) }
}

let c = spawn Counter()
c ! Inc(5)
c ! Inc(7)
c ! Get(self())
print(receive())         # 12
```

---

## Remote agents

```reptilian
# remote_counter.rep
agent Counter {
    state = 0
    on Inc(n)     { state = state + n }
    on Get(reply) { reply.send(state) }
}

fn main() {
    let c = spawn_on("127.0.0.1:7070", Counter())
    c ! Inc(5)
    c ! Get(self())
    print(receive())
}

main()
```

Worker: `rept serve 7070`. Client:
`rept run --connect 127.0.0.1:7070 remote_counter.rep`.

---

## Native build

Typed functions compile to machine code. Anything outside the scalar
subset falls back to the interpreter.

```reptilian
# native_fib.rep
fn fib(n: Int) -> Int {
    if n < 2 { n } else { fib(n - 1) + fib(n - 2) }
}

fn main() -> Int {
    fib(20)
}
```

    $ rept build native_fib.rep -o fib
    $ ./fib
    6765

    $ rept run --jit native_fib.rep
    6765

The native backend covers:

- `Int`, `Float`, `Bool`
- `Str`
- user structs of the above (<= 128 bytes)
- arithmetic, comparison, if/else/while
- `manual { ... }` with `alloc` / `free`
- direct calls to other native-eligible functions
- builtins: `print`, `length`, `str_concat`, `int_to_str`

Everything else — lists, maps, closures, agents, generics — goes
through the interpreter. See `docs/10-native-backend.md`.

---

## Checking your program

`rept check` runs three passes:

1. **Types** — coverage, annotation mismatches, arity, inferred types.
2. **Ownership** — use-after-move, borrow conflicts, borrow end lines.
3. **Manual memory** — `alloc` / `free` balance per control-flow path.

    $ rept check program.rep
    type coverage: 100% (N/N)
      let x: Int
      fn add: Fn { params: [Int, Int], ret: Int }
    moves: 2, borrows: 3, ownership errors: 0
    borrow of xs ends at line 8
    manual allocs: 1, frees: 1, errors: 0

`--strict` promotes any of these to a hard error:

- type coverage below 100%
- any annotation mismatch
- any use-after-move or borrow conflict
- any leaked allocation

Use `--strict` in CI.

---

## Formatting

    rept fmt file.rep
    rept fmt -w file.rep

Canonical, idempotent.

---

## Where to go next

- `docs/01-design-principles.md`
- `docs/06-ownership-roadmap.md`
- `docs/10-native-backend.md`
- `docs/11-distributed.md`
- `docs/adr/`