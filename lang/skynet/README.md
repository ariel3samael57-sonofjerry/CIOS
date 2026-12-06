# Skynet

Skynet is CIOS's small systems language. v0.1.1 is a tree-walking reference
interpreter: readable source, immutable bindings unless marked `mut`, no
implicit nulls, and expected failures as `Ok` / `Err` values. The language is
specified in [SPEC.md](SPEC.md). The interpreter is pure Python 3 and uses
only the standard library.

```text
lang/skynet/
  SPEC.md          language specification
  STDLIB_FS.md     sandboxed fs stdlib (v0.1.1)
  STDLIB_AI.md     optional local-llm ai stdlib (v0.1.1)
  STDLIB_HASH.md   sha256 hash stdlib (v0.1.1)
  STDLIB_PROC.md   subprocess stdlib (v0.1.1)
  STDLIB_FIXED.md  Q16.16 fixed-point stdlib with exact sqrt
  VERSION          0.1.1
  skynet/          lexer, parser, evaluator, REPL, CLI, formatter,
                   checker, fs, ai, hash, and proc stdlib
  examples/        hello, fizzbuzz, closures, errors
  tests/           pytest suite, including fs and ai
  jobs/            optional server jobs written in Skynet
```

## Run a program

From this directory:

```bash
python3 -m skynet examples/hello.sky
python3 -m skynet examples/fizzbuzz.sky
python3 -m skynet                 # REPL
python3 -m skynet --help
```

From the repository root:

```bash
PYTHONPATH=lang/skynet python3 -m skynet lang/skynet/examples/hello.sky
```

Exit `0` means the program ran. Exit `1` is a language fault, printed as
`error: <message> at <file>:<line>:<column>`. Exit `2` means the command line
was wrong or the file was missing.

```sky
print("hello, world");

fn divide(a, b) {
    if b == 0 {
        return Err("division by zero");
    }
    return Ok(a / b);
}
```

`examples/hello.sky`, `examples/fizzbuzz.sky`, `examples/closures.sky`, and
`examples/errors.sky` are the short tours of output, loops, closures, and
`Result`.

## Format code

`skynet fmt` is a token-based canonical formatter (4-space indent, one
statement per line, `} else {` together, comments preserved):

```bash
python3 -m skynet fmt examples/hello.sky        # print formatted source
python3 -m skynet fmt --check jobs/lang_sync.sky  # exit 1 if unformatted
python3 -m skynet fmt -w examples/*.sky         # rewrite in place
```

Invalid input fails with the lexer's error; the formatter never silently
mangles a file. All shipped `.sky` files are kept canonical (the test suite
checks this).

## Check code

`skynet check` type-checks a program without running it, using the same
inference core as the C backend (parameters from call sites, returns from
`return`s, locals from initializers). It reports every issue it can find,
one per top-level unit:

```bash
python3 -m skynet check examples/fizzbuzz.sky   # silent, exit 0
python3 -m skynet check jobs/lang_sync.sky      # lists what it cannot prove
```

Exit `0` means clean, `1` means at least one issue (printed as
`error: <message> at <file>:<line>:<column>`), `2` means the command line
was wrong or a file was missing. The checker covers the full language the
C backend lowers: lists, maps, closures, `Result`, and file imports, with
opaque types for containers (element types are checked at run time).
`skynet check` on `jobs/lang_sync.sky` still reports the `fs` import,
which the static backend rejects (interpreter-only).

## C codegen (v2)

`skynet.codegen.generate(source, filename, base_dir)` lowers a program to
freestanding C11 for the CIOS kernel: no libc, no `malloc`, only
`<stdint.h>`, `<stddef.h>`, `<stdbool.h>`. Values are boxed (`sky_value`,
a tagged union); lists, maps, results, and closures are arena objects
(4 MiB bump allocator, overridable with `-DSKY_ARENA_SIZE`); strings
carry a length, so embedded NULs survive. Every expression evaluates in
interpreter order (callee, then arguments left to right), and every
runtime fault traps through `sky_trap(msg, file, line, col)` with the
interpreter's exact error text — including division by zero, which
traps instead of raising SIGFPE. The host provides the print hooks, the
trap, and two float helpers (`sky_format_f64`, `sky_parse_f64`); the
test harness in `tests/test_codegen.py` shows the contract.

Covered: lists, maps, `Result` (`Ok`/`Err`/`?`), indexing and member
access, closures (captured variables are shared cells), file imports
(initializers run dependencies-first), and the full builtin set except
the stdlib modules. Interpreter-only stdlib imports (`fs`, `ai`, `hash`,
`proc`) are rejected with a clear error, not silently miscompiled.

Documented divergences from the interpreter, all asserted in the tests:
`INT64_MIN / -1` and `-INT64_MIN` trap "integer overflow" (the
interpreter returns 2**63, which does not fit in int64), and signed
`+`/`-`/`*` overflow wraps mod 2**64 (the interpreter has big ints).
Float `%` may differ from `fmod` in the last bit at large magnitudes
(it is computed without libm). Recursion is capped at 1000 call frames
and 256 nesting levels, both trapping "recursion limit exceeded".

## Tests

pytest is only the test runner. The interpreter does not import it.

```bash
python3 -m pip install pytest
cd lang/skynet && python3 -m pytest -q
```

The suite covers the lexer, the parser, the evaluator, the formatter, the
`fs` and `ai` stdlibs, and a CLI run of every file in `examples/`. CI runs
the same command in the `static` job.

## Roadmap

1. **Bytecode VM.** Compile the AST to a small stack bytecode and interpret
   that, still in process, so the operational semantics are pinned down before
   any native backend.
2. **C codegen for the CIOS kernel.** Done (v2): the full language lowers
   to freestanding C, with explicit `Result`, no implicit null, and
   integer overflow as a fault. The generated code targets the kernel,
   not a hosted libc program.
3. **Self-hosting.** Rewrite the compiler in Skynet and build it with the C
   backend, so it can run as a CIOS userland tool.

v0.1.1 stays dynamically checked. The type rules in the spec are the contract
those later stages will enforce up front.

## fs stdlib (v0.1.1)

`import "fs"` loads a sandboxed filesystem module. Writes are allowed only
under `SKYNET_FS_WRITE_ROOT` (the EC2 launcher sets this to `~/cios/out`).
Credential-like paths are refused. See [STDLIB_FS.md](STDLIB_FS.md).

## ai stdlib (v0.1.1)

`import "ai"` calls an optional local LLM helper (`ai.gen`). On the
CIOS EC2 workspace this shells out to `~/cios/bin/llm` for a single prompt
and exits. The child environment is stripped of cloud and exchange tokens.
See [STDLIB_AI.md](STDLIB_AI.md).

## hash stdlib (v0.1.1)

`import "hash"` gives SHA-256 for strings (`hash.sha256`, pure) and files
(`hash.sha256_file`, streamed, returns a `Result`). Credential-like paths
are refused, the same way `fs` refuses them. See
[STDLIB_HASH.md](STDLIB_HASH.md).

## fixed stdlib

`import "fixed"` gives Q16.16 fixed-point arithmetic on plain `i64`
values (`fixed.mul`, `fixed.div`, `fixed.sqrt`, ...). `fixed.sqrt` is
exact: it returns the floor of the true square root, within one ulp
(2^-16). Interpreter-only. See [STDLIB_FIXED.md](STDLIB_FIXED.md).

## proc stdlib (v0.1.1)

`import "proc"` runs a child process (`proc.run(argv)`, no shell) and
returns its exit code and captured output as a `Result` map. Stdin is
closed, the child environment is stripped of tokens, output is capped at
1 MiB per stream, and every run has a timeout. See
[STDLIB_PROC.md](STDLIB_PROC.md).

`hash` and `proc` are interpreter-only: the C backend rejects programs
that import them.
