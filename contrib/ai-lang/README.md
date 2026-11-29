# ai (v1.1.0)

A statically-typed, C-syntax programming language where LLM inference is a checked primitive (`infer<T>`), side effects are declared and enforced, and every program ships an auditable build manifest.

**Status:** v1.1.0 — parser + TypeScript transpiler + type checker + closed-loop self-evolution. All examples compile, pass type checking, and run; 87 conformance tests + 18 formatter tests + 30 loop tests + linter self-tests pass.

## Naming Convention

| Layer | Name |
|---|---|
| Language | ai |
| Source extension | `.ai` (primary), `.ail` (editor alias) |
| Compiler binary | `aic` |
| Module namespace | `ai::` |
| MIME type | `text/x-ai-source` |

## Quick Start

```bash
npm install
npm run build
npm test                                        # 87 conformance + 18 formatter + linter tests
node dist/src/index.js examples/hello.ai        # transpile + type-check all three examples
node dist/src/index.js examples/greeting.ai
node dist/src/index.js examples/error_demo.ai
node dist/src/index.js build examples/calc_main.ai  # project build: entry + imports, checked together
node dist/src/index.js fmt examples/hello.ai    # format in place (aic fmt --check to verify)
node dist/src/index.js lint examples/hello.ai   # lint (balanced delimiters, strings, banned && / ||)
npx tsc --strict --module commonjs --outDir run examples/hello.ts && node run/hello.js
```

Note: generated files are checked with strict TypeScript settings (that is `aic`'s contract). When compiling them yourself, pass `--strict`.

`aic` transpiles `.ai` to `.ts`, writes a build manifest, and then **type-checks the generated TypeScript with the TypeScript compiler API**. If the generated program does not type-check, `aic` exits 1 with a structured `AI0030` error listing the problems.

Diagnostics come in two shapes: JSON (default) and the shared CIOS one-line form `file:line:col: CODE: message` (`aic --diagnostics=text ...`). The linter and the type checker both emit the one-line form, so editors and the cross-language tooling can parse every diagnostic the same way.

## Tutorials

- [From DSL to a compiled test-contract on the local chain](docs/tutorial.md) —
  write a DSL contract, generate Solidity with `sol-emit-aigen`, compile
  with `solc`, deploy to a local Anvil chain with the Skynet Sepolia
  deploy tooling. Local chain / Sepolia only, never mainnet.

## Design Principles

- No implicit casts.
- `Int` and `Float` are distinct types: mixing them (arithmetic, comparison, assignment, arguments, returns) is `AI0032`. `Int / Int` is integer division (truncates toward zero); `Float / Float` keeps the fraction.
- No assignment inside expressions; assignment is a statement, and only `var` variables and struct fields may be assigned.
- Keyword operators `and`, `or`, `not` (lowered to `&&`/`||`/`!` in the TS backend).
- Immutable by default (`let` → `const`, enforced by the type checker); mutable via `var`.
- Non-nullable by default; `String?` for nullable.
- `Result<T, E>` over exceptions — including inside the `infer` runtime, which never throws.
- Explicit effects, **enforced**: `effect(infer)` and `effect(io)` are required (directly or transitively, including in `if`/`while` conditions) or the compile fails (`AI0021`/`AI0025`).
- Entry point contract: `fn main() -> Result<(), Error>` (or `Result<(), AIError>`) — anything else is `AI0027`.
- `infer<T>` is a checked primitive: JSON Schema derived from struct `T` (nested structs resolved; `Result` fields and recursive structs rejected with `AI0026`), the **runtime validates** the model's response (one retry), and failures are returned as `Err` with typed codes.
- Struct literals: `Point { x: 1, y: 2 }` — unknown fields are `AI0024`.
- `for`/`in` loops over `List<T>`; list literals `[1, 2, 3]`; the loop variable is immutable and scoped to the loop body.
- Structured, machine-readable error codes.
- Unit type `()`; qualified stdlib calls `io::println(...)` / `std::io::print(...)`.

## v1.1.0 Scope

- Lexer with keyword operators and symbol-banning rules
- Recursive-descent parser (unit type, assignment statements, struct literals, member access, qualified calls)
- Structured errors `AI0001`–`AI0099` (see SPEC.md)
- TypeScript transpiler backend with real type checking (via `tsc` API, strict)
- Transitive effect checking (`infer`, `io`)
- Build manifest generator
- `for`/`in` loops over `List<T>` (loop variable is `const`-scoped to the body; iterating a non-List is `AI0031`), plus list literals `[1, 2, 3]`
- JSON Schema derivation for `infer<T>` structs (nested structs resolved; nullable fields stay **required**)
- `infer<T>` runtime: provider call, schema validation, bounded retry, typed `Result` failure contract
- 87-test conformance suite + 18 formatter tests + linter self-tests (`npm test`); examples double as tests; negative cases live in `tests/fixtures/`
- Project builds: `aic build <entry.ai>` resolves `import`s transitively and checks all files together (one namespace; see SPEC.md §10)
- `aic fmt` / `aic lint` developer tools (formatter is token-based; linter is a small C binary built by `npm run build`)
- Closed-loop self-evolution: `npm run evolution` runs one cycle from the roadmap in `EVOLUTION-ROADMAP.md` (see below); every step is gated, recorded, and committed separately

## Closed loop (self-evolution)

The language develops itself. The loop (`src/loop/`, merged from the Drive 1.1.0 automation tree and rewired) runs one cycle per invocation:

1. **Read** `EVOLUTION-ROADMAP.md` — the research brief, in-repo — and pick the next highest-priority pending item per its Part H phasing (Phase 0 foundation is done; the loop starts at N1).
2. **Re-verify** the item's cited sources (arXiv IDs, URLs, named works) before implementing. Unverifiable sources → the step is recorded and skipped.
3. **Implement** via the model engine (`~/cios/bin/cios-model`, falling back to `~/cios/bin/llm`): the model returns a unified diff, validated (contrib/ai-lang only; never the roadmap or the loop's own state) and applied with `git apply`. The prompt includes the relevant source code (the engine is one-shot — the model cannot read files itself), budgeted under cios-model's 60,000-character prompt cap; patches apply with `--recount` (hunk counts recomputed) plus a fuzzy fallback for near-miss context, and a failed apply is retried once with the exact file excerpts fed back.
4. **Gate**: `npm run build` + `npm test` (+ the Skynet pytest suite) must pass, with one repair retry. A failing step is reverted, recorded, and skipped — never landed.
5. **Release**: patch version bump + CHANGELOG entry + release manifest in `releases/`.
6. **Record**: a per-step record in `evolution/log/` (what changed, why, which research motivated it, verification + test evidence) and a state update in `evolution/state.json`.
7. **Commit**: one commit per landed step. The loop never runs `git push`.

```bash
npm run evolve:dry-run          # pick the next item, verify sources, change nothing
npm run evolution               # run one live cycle (needs a clean worktree)
npm run evolution -- --item=N3  # attempt a specific roadmap item
```

**Guardrails (baked in, not a human gate):** every step must keep the test suite green and the compiler building, or it does not land; every step is recorded; every step is a separate commit (reversible with `git revert`); a step that cannot satisfy the above is skipped and recorded, then the loop moves on. An item gets 3 attempts before it is marked `blocked`.

**Decision gates:** G8 (gradual typing) needs Adam's explicit decision before implementation — the loop records a decision-gated skip and moves on unless `evolution/G8-APPROVED.md` exists. Part G of the brief (rejected ideas) is never implemented.

**No human gate by design:** the automation runs with `human_gate: false` and no safety governor — Adam's explicit, informed choice (2026-11-23). The OS upgrader from the Drive tree is merged but **dormant** — its outputs are stubbed simulations, and the cycle does not call it.

**How to stop it:** remove the cron entry (weekly, Sunday 05:00 ET; see the loop worktree) — or just leave the loop worktree dirty and the cycle refuses to run. Nothing the loop does is irreversible: every step is its own commit on the loop branch.

## Projects (multi-file)

`aic <file.ai>` checks one file standalone. For programs split across files, use `aic build`:

```bash
node dist/src/index.js build examples/calc_main.ai   # builds calc_main.ai + calc_math.ai
```

Module resolution: `import foo;` loads `foo.ai` next to the importing file; `import foo::bar;` loads `foo/bar.ai`. Imports resolve transitively, circular imports are rejected (`AI0033`), and the whole project is checked together — cross-file calls, struct references, and effect propagation all work. The build manifest lists every module. `import std::io;` is the built-in stdlib (no file).

`benchmark/` contains a harness that tests the language's core claim — that
`ai` is as easy for a code-generating model to author as TypeScript. It runs
six tasks against a model in both languages, scoring **hidden behavioral
tests** (never compilation alone), with a bounded repair loop that feeds
structured errors and failing cases back to the model.

```bash
# no API key needed — canned end-to-end self-test
npm run bench:selftest

# live run against an OpenAI-compatible provider
BENCH_API_KEY=... npm run bench
```

See [benchmark/README.md](benchmark/README.md) for metrics, CLI flags, and
the design rationale (including why tasks avoid `infer<T>`).

## v0.1 Non-Scope / Known Limitations

- Native codegen / LLVM
- Package manager
- Full standard library (v0.1 ships `io::println`, `io::print`)
- Match / pattern-matching statements (Result unwrapping is via `if (r.ok)` narrowing)
- `for`/`in` iterates `List<T>` only (no ranges, no string iteration yet)
- `Int` and `Float` both map to TypeScript `number` in the generated code, but the aic static checker enforces the split before emission, so integer-only arithmetic **is** enforced (see SPEC.md §9)
- `Error` and `AIError` are runtime-shim types, not language-declared structs
- A project is one namespace: two modules cannot define the same function or struct name (duplicate definitions are `AI0034`); there is no `pub`/visibility system yet (`pub`/`as` are reserved)

## infer<T> runtime contract

`infer<T>(prompt: "...")` returns a `Result` — it never throws. It calls the configured provider (env: `AI_API_KEY`, `AI_URL`, `AI_MODEL`), validates the JSON response against the schema derived from `T`, and retries schema failures once. All failures are `Err` values:

```json
{ "ok": false, "error": { "code": "AI0101", "message": "Schema validation failed after 2 attempts", "detail": ["$.confidence: missing required field"] } }
```

Codes: `AI0100` (no provider configured), `AI0101` (schema validation failed), `AI0102` (provider request failed).
