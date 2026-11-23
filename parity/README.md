# Cross-language parity corpus (X2)

The SC web3 track is the same job shape triplicated across AI lang,
Skynet, and Reptilian — but nothing verified the three languages
produce equivalent results. This directory is that verification: a
shared golden-test corpus plus the runner that enforces it. It
completes queue job #360 (cross-language parity tests for one ERC-20
template across AI lang, Skynet and Reptilian).

## Layout

```
parity/
  README.md            this file
  DIAGNOSTICS.md       the shared diagnostic format + code registries
  run_parity.py        the runner (single command, see below)
  tests/
    test_parity.py     pytest entry point (runs the runner end to end)
  erc20/
    spec.json          the shared ERC-20 spec (single source of truth)
    erc20.dsl          the spec in AI Lang DSL form (for sol-emit-aigen)
    behavior.md        shared behavior spec + harness scenarios (follow-up)
    pinned/            pinned model replies (see "Why pinned?" below)
      ailang_generation.txt
      skynet_generation.txt
    golden/            golden expected outputs
      ailang.sol       AI lang's ERC-20
      skynet.sol       Skynet's ERC-20
      reptilian.sol    Reptilian's ERC-20
      abi.json         the exact ABI all three must expose
```

Location choice: a top-level `parity/` directory, not
`web3/parity/`, because the corpus is cross-language infrastructure
(shared specs, golden tests, diagnostics) rather than part of any one
language's web3 module. Future parity targets (ERC-721, multisig,
…) live here as siblings of `erc20/`.

## Run it

```sh
python3.11 parity/run_parity.py
```

One command, exit 0 on pass, 1 on any drift or failure. Requires
python3.11 (the Skynet package needs 3.10+), solc 0.8.39, and cargo
(for the Reptilian emitter). Or via pytest:

```sh
python3.11 -m pytest parity/tests/ -q
```

The runner, per language: regenerates the ERC-20 through the
language's real emitter code path, diffs it against the golden
`.sol`, compiles it with solc (same flags as
`tools/compile-solidity-templates.sh`), and compares its ABI against
the golden ABI. Any drift fails loudly with a diff.

To update the goldens after an intentional spec change:

```sh
python3.11 parity/run_parity.py --update-golden
```

This rewrites `golden/*.sol` and `golden/abi.json` from the current
regenerated outputs — but only when all three compile and their ABIs
agree. Review the diff before committing; never use it to silence a
parity failure you have not understood.

## What the parity tests verify (and what they do not)

Verified:

- **(a) Compilation.** All three emitted contracts compile clean
  with solc 0.8.39 (+ OpenZeppelin include path, as in
  `tools/compile-solidity-templates.sh`), with non-empty bytecode.
- **(b) Interface equality.** All three expose *exactly* the golden
  ABI: the same functions (`transfer`, `approve`, `transferFrom`,
  plus the public state-variable getters), events (`Transfer`,
  `Approval`), custom errors, and constructor. Implementation
  differences are allowed — AI lang uses `external` functions with
  internal helpers, Skynet and Reptilian use `public` functions with
  inline checks — but the interface must match entry for entry.

Not verified (deferred, specified in `erc20/behavior.md`):

- **Behavioral equivalence.** Driving the three compiled contracts
  through the same calls and comparing results needs a local EVM,
  and there is none on the CIOS host (no anvil/geth/ganache, no
  py-evm; queue job #251, the local test-chain install, failed).
  `erc20/behavior.md` specifies the expected behavior and the
  ten harness scenarios (B1–B10) so the harness can be built
  without re-deriving them. Until it exists, behavioral equivalence
  rests on that document plus code review of the golden files.

## Why pinned?

The AI lang and Skynet Solidity emitters are LLM-backed
(`sol-emit-aigen`, `sol_emit_aigen.generate`): the same prompt does
not produce byte-identical output twice. A golden test cannot diff
against a live model call, so the corpus pins the model reply per
language (`pinned/*_generation.txt`, fenced as the model would
return it) and drives the real emitter code path — prompt building,
fence extraction, structural review, pattern-lint gate — with the
pinned reply. The runner still catches drift in the emitter code
itself: if a change to prompt building, extraction, or review alters
or rejects the output, the run fails. Re-pinning after a deliberate
emitter change means regenerating with a live model call and
reviewing the new output like any other golden update.

## Reptilian's emitter

`rept-contract` is a stack-oriented contract DSL that compiles to
RVM1 bytecode — it cannot emit Solidity, and the DSL cannot express
an ERC-20 at all (i64 scalar state, no function parameters, no
mappings, no addresses). So Reptilian's parity output comes from a
dedicated minimal emitter added for this corpus,
`rept_contract::emit_erc20_solidity` in
`contrib/reptilian/crates/rept-contract/src/sol_emit.rs`, which
emits the shared ERC-20 shape from `spec.json` (contract name
parameterized). A general DSL-to-Solidity emitter is follow-up work
for when the DSL grows parameters, addresses, and mappings; the
parity runner is the test that will gate it.

## Design notes for the interop layer

X2 is foundational to the interop layer (research brief, Part D),
and this corpus is built so that layer can build on it:

- **One spec, many targets.** `spec.json` is the single source of
  truth for the ERC-20; each language derives its output from it.
  The interop layer's IDL-first interfaces (brief I2) want exactly
  this shape: a language-neutral spec with per-language generators.
  A future WIT/IDL rendering of the same spec should live next to
  `spec.json` and be checked by this runner.
- **Golden tests as conformance tests.** The runner is a conformance
  harness: "does this language's output match the shared spec?" The
  interop conformance suites (brief I1/I5) should reuse this
  pattern — a shared spec, golden outputs, one runner — rather than
  inventing a second harness.
- **Diagnostics as the shared surface.** `DIAGNOSTICS.md` defines
  the one-line diagnostic shape every CIOS language's check/lint
  paths now emit. The interop layer's tooling (and the LSP hub,
  brief L4) can parse diagnostics uniformly instead of per-language
  scraping. Do not add a new diagnostic format; extend the
  registries in `DIAGNOSTICS.md`.
- **What this corpus deliberately does not do:** it does not build
  the interop layer itself — no FFI, no IDL bindings, no shared
  runtime. It builds the verification surface the interop layer
  will stand on.
