# Skynet style and idioms

- Tree-walking interpreter in Python stdlib (`python3 -m skynet file.sky`). No implicit nulls; failures are `Ok` / `Err`.
- Immutable bindings unless marked `mut`. Keep examples and tests next to the change.
- Stdlib is sandboxed `fs` and optional `ai`. Do not add unsandboxed host access.
- Upcoming work: bytecode VM, then freestanding C codegen for the CIOS kernel, then self-hosting.
- Tests: `python3 -m pytest -q` in `lang/skynet`. CI runs the same.
- Prefer `.sky` source, a small unified diff, and a test that runs under pytest.
