# Borg Language Reference

<!-- drafted by the CIOS dev queue (job #438); merged on green host gate, reported -->
## Overview

Borg is an autonomous programming language for IoT devices and IOTA
applications (see `contrib/borg/README.md` and `contrib/borg/DESIGN.md`).
Programs are deterministic, small-footprint, and paper/testnet only:
no mainnet, no real wallets, no live trading, no secrets in code.

## Syntax

A Borg program is a sequence of statements. The lexer (`borg/lexer.py`,
`BorgLexer`) splits source into tokens; the parser (`borg/parser.py`,
`Borg.parse`) builds an AST from `borg/ast_nodes.py`. Statements end
at line boundaries; blocks are indented like Python. Comments start
with `#`. Identifiers are alphanumeric names starting with a letter.

## Types

Literals: `int`, `float`, `string`, `bool`, `None` (`Literal` node).
Compound values are built with indexing (`Index`, e.g. `arr[i]`) and
attribute access (`Attribute`, e.g. `obj.attr`). There is no implicit
conversion: an operator applied to mismatched types is an error.

## Statements and expressions

- Assignment: `Assign` (`x = expr`).
- Control flow: `If` (with optional else), `While`, `For`, `Return`, `Pass`.
- Definitions: `FunctionDef` (`def name(params): ...`) and `ClassDef`.
- Expressions: `BinaryOp` (`+ - * / == !=`), `UnaryOp` (`-`, `not`),
  `Call` (`f(args)`), `Identifier`, `Literal`.
- Device and stream declarations: `DeviceDecl(name, type)` declares a
  device; `StreamDecl(name, source, sink)` declares a data stream.

## Builtins

- `sensor_read(id)`: read a sensor value (see `tests/test_iot.py`).
- `actuator_write(id)`: write to an actuator.
- `scheduler_task(id)`: run a scheduled task (`borg/iot/scheduler.py`
  hooks `on_task_start` / `on_task_end`).

## IoT API

- CoAP: `borg.iot.coap.send_coap(data, address, port)` sends a signed
  message to a device address.
- Scheduler: tasks registered with the IoT runtime run on the device;
  keep handlers short and deterministic for constrained hardware.

## IOTA API

- Streams: `borg.iota.streams.create_channel()` creates an
  authenticated channel for publishing sensor data to the Tangle.
- Client, transfers, and identity: offline tests against a mocked
  Tangle live in `tests/test_iota.py` (publish/fetch, feeless
  transfers, channels, `did:iota:testnet:` identities). Real
  endpoints are testnet only; the mock is the default in tests.

## Testing

Run the offline suites with no network: `python3
contrib/borg/tests/test_iota.py` and `python3
contrib/borg/tests/test_e2e.py`. The end-to-end test signs simulated
sensor readings and verifies they land on the mocked Tangle.
