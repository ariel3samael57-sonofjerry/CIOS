# Skynet `proc` stdlib (v0.1.1)

This module is part of Skynet v0.1.1. It lets Skynet programs run a child
process and capture its output. Import it with:

```sky
import "proc";
```

`import "proc"` is a reserved stdlib name (not a file path). The module is
built in the interpreter.

## Functions

| Call | Result |
| --- | --- |
| `proc.run(argv)` | `Ok` map, or `Err` (spawn failure, timeout, bad argv) |
| `proc.run(argv, timeout)` | same, with a timeout in seconds (1-600, default 60) |

`argv` is a list of strings, passed directly to `exec`: there is no shell,
so metacharacters (`;`, `|`, `$()`, ...) are never interpreted. The result
map has four keys:

| Key | Meaning |
| --- | --- |
| `code` | exit code (`int`) |
| `stdout` | captured standard output (`str`) |
| `stderr` | captured standard error (`str`) |
| `truncated` | `true` when either stream hit the 1 MiB cap |

A non-zero exit is **not** an error: `run` returns `Ok` with the exit code
in the map, so the caller decides what a failure means. Only spawn failures
(missing binary), timeouts, and invalid arguments are `Err`.

```sky
import "proc";

let r = proc.run(["/bin/echo", "hi"]);
if is_ok(r) {
    let out = unwrap(r);
    print(out["code"]);    // 0
    print(out["stdout"]);  // "hi\n"
}
```

Wrong argument types are language faults, like the other builtins. An empty
argv list is `Err`.

## Safety

- **No shell.** `argv` is a list; there is no way to pass a shell command
  string, so injection through arguments is impossible by construction.
- **Closed stdin.** The child's stdin is `/dev/null`, so it cannot block
  reading the terminal or the parent's input.
- **Reduced environment.** The child gets only a small allowlist (`PATH`,
  `HOME`, `USER`, locale, terminal) -- no `AWS_*`, `GITHUB_*`, `KRAKEN_*`,
  `SSH_*`, or other token variables. See `skynet/childenv.py`, shared with
  `ai.gen`.
- **Timeout.** Every run has a timeout (default 60s, `SKYNET_PROC_TIMEOUT`
  or the second argument, capped at 600s). A run that times out is killed
  and returns `Err`.
- **Output cap.** Each stream is capped at 1 MiB; `truncated` reports when
  the cap was hit, so a runaway child cannot fill memory.

## C backend

`proc` is interpreter-only. The freestanding C backend rejects any program
that imports it (imports are unsupported by the C backend), so a program
that shells out can never silently miscompile to native code.
