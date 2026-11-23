# Skynet `hash` stdlib (v0.1.1)

This module is part of Skynet v0.1.1. It gives Skynet programs SHA-256 for
strings and files. Import it with:

```sky
import "hash";
```

`import "hash"` is a reserved stdlib name (not a file path). The module is
built in the interpreter.

## Functions

| Call | Result |
| --- | --- |
| `hash.sha256(text)` | hex digest of the UTF-8 encoding of `text` (plain `str`, not a `Result`: hashing a string cannot fail) |
| `hash.sha256_file(path)` | `Ok` hex digest, or `Err` (missing, not a file, unreadable, or a refused path) |

`sha256_file` streams the file in 64 KiB chunks, so hashing a large file
does not load it into memory.

```sky
import "hash";

print(hash.sha256("hello"));
// 2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824

let digest = hash.sha256_file("/home/ec2-user/cios/out/report.txt");
if is_ok(digest) {
    print(unwrap(digest));
}
```

Wrong argument types are language faults, like the other builtins.

## Safety

`sha256_file` refuses credential-like paths the same way `fs` refuses them
(`.env`, `*.pem`, `*.key`, `id_ed25519`, names containing `secret` or
`credential`, `~/.ssh`, and the live trading bot trees): a hash of a secret
still lets an attacker verify guesses. See [STDLIB_FS.md](STDLIB_FS.md).

## C backend

`hash` is interpreter-only. The freestanding C backend rejects any program
that imports it (imports are unsupported by the C backend), so a program
that hashes can never silently miscompile to native code.
