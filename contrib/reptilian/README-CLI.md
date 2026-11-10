# Reptilian: simple command-line starter

This package includes the Reptilian language source from the supplied Library ZIP and a small `reptil` launcher.

## Requirements

- A Rust toolchain with Cargo: https://rustup.rs/

## Build

```sh
cd reptilian
./setup.sh
```

## Use

```sh
./reptil repl                       # interactive prompt
./reptil run examples/hello.rep     # run a source file
./reptil check examples/hello.rep   # run language checks
./reptil fmt -w examples/hello.rep  # format source in place
```

The launcher forwards arguments to the language's `rept` executable. Other supported commands include `build`, `kernel`, and `serve`. Run `./reptil` without arguments to see the CLI usage.

## Layout

- `crates/`: compiler, runtime, and CLI components
- `examples/`: sample `.rep` programs
- `tests/`: language tests
- `reptil`: convenient launcher
- `setup.sh`: release build helper

The initial build may download Rust crate dependencies. After building, running local `.rep` files does not require a network connection.
