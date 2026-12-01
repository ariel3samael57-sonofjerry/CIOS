# SEAL modules & packages (3.5.0)

## Files and `use`

`use "path.seal";` loads another file into the same program.
Resolution is recursive and deduped by resolved path, so diamond
imports load a file once. Paths resolve in this order:

1. relative to the importing file's directory;
2. each directory in `SEAL_PATH` (PATH-style, `:`-separated);
3. the compiler's own `std/` directory and the `contrib/seal/`
   directory itself.

`::` is converted to `/`, and `.seal` / `/mod.seal` suffixes are
tried, so all of these find the std fs module:

```seal
use "std/fs.seal";
use "std::fs";
use "fs";
```

Absolute paths work too. An unresolvable `use` is a compile error
listing where it looked.

## Visibility: `pub`

- `pub fn` is visible to other files and packages. (`pub` also marks
  the function exported for C builds.)
- A plain `fn` is private to its defining file: calling it from
  another file is a check error ("cannot call private function ...
  mark it pub"). The checker tracks each function's origin file.
- `main` is exempt from the privacy rule.

```seal
// libutil.seal
pub fn util_double(x: Int) -> Int { return x * 2; }

// multifile.seal
use "libutil.seal";
fn main() -> Unit { print(util_double(21)); }  // 42
```

See `examples/multifile.seal` and `examples/pkg_priv/` (a privacy
demo: calling a private helper from another file fails the check).

## `mod` blocks

A `mod` block groups functions under a namespace. Module functions
are flattened to `modname_fnname` at check time; `pub` members are
also callable by their short name when it is free, and
`mod::fn(args)` call syntax maps to the mangled name:

```seal
mod math {
    fn secret_double(x: Int) -> Int { return x * 2; }
    pub fn square(x: Int) -> Int { return x * x; }
}

fn main() -> Unit {
    print(math_square(6));          // 36 (also callable as square(6))
    print(math::square(6));         // same call, :: syntax
    print(math_secret_double(3));   // 6 — mangled name, same file only
}
```

See `examples/mod_pub.seal`.

## Packages: Seal.toml

A package is a directory with a `Seal.toml`:

```toml
name = "pkgapp"
version = "1.0.0"
entry = "src/main.seal"
sources = []
deps = ["../pkg_lib"]
output = "target/pkgapp"
```

| Key | Meaning |
|-----|---------|
| `name` / `version` | package identity (`sealc project version` prints them) |
| `entry` | entry `.seal` file, relative to the package root |
| `sources` | extra files/dirs merged into the build (the entry is excluded) |
| `deps` | local path dependencies: a directory with its own `Seal.toml`, a directory of `.seal` files, or a single `.seal` file |
| `output` | default binary path for `sealc project build` |

Commands:

```sh
sealc project init -C myapp --name myapp   # Seal.toml + src/main.seal
sealc project check -C myapp               # typecheck entry + sources + deps
sealc project build -C myapp [-o out]      # native binary (default target/<name>)
sealc project version -C myapp             # prints "name version"
sealc pkg init -C myapp
sealc pkg add ../other -C myapp            # appends to deps in Seal.toml
sealc pkg lock -C myapp                    # writes Seal.lock (name/version/deps)
sealc pkg status -C myapp                  # prints name, version, deps, lock
```

See `examples/project/`, `examples/pkg_app/` + `examples/pkg_lib/`.

## C hosting: `export` / `build`

`export fn` marks functions for C callers. `sealc build file.seal
-o dir/` emits a linkable `.o` plus a `.h` declaring the exports and
a `.c` copy of the generated source:

```sh
sealc build libadd.seal -o out/
# out/libadd.o  out/libadd.h  out/libadd.c
```

The header declares each `export` (and `pub`) function with C types;
a host program links the object and calls them directly. See
`examples/libadd.seal` + `examples/host.c`.
