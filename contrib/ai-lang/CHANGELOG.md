# Changelog

## [1.1.0] — 2026-11-23

Closed-loop self-evolution, merged from the Drive 1.1.0 automation tree and rewired (per Adam's explicit approval, 2026-11-23).

- **Closed loop** (`src/loop/`): the language develops itself from the research brief in `EVOLUTION-ROADMAP.md`. One cycle = read roadmap → pick next item per Part H phasing → re-verify cited sources → implement via the model engine (`cios-model` / `llm`) → gate (`npm run build` + `npm test` + Skynet pytest, one repair retry) → release (patch bump + changelog + manifest) → record → commit. Never `git push`. See README "Closed loop (self-evolution)".
- **Evolution roadmap**: the full research brief lives in-repo at `EVOLUTION-ROADMAP.md` (N1–N15, L1–L7, I1–I6, M1–M6, G1–G10, plus Phase 0 A1–A5, all done). G8 (gradual typing) is decision-gated — the loop skips it until `evolution/G8-APPROVED.md` exists. Part G rejected ideas are never implemented.
- **Loop machinery**: `ecosystem.ts` (orchestrator), `roadmap.ts` (brief parser + phasing + state), `engine.ts` (model engine: diff in, patch out), `verify.ts` (source re-verification), `selfdebug.ts` (real compile-based debugging — the Drive version called a nonexistent inference runtime), `release_runner.ts` (real build/test gates and real releases — the Drive version wrote placeholder artifacts), `feature_store.ts` + `observer_automation.ts` (secondary research backlog), `enriched-manifest.ts`, `os_upgrade.ts` (merged but dormant — its outputs are stubbed simulations).
- `npm run ecosystem` / `npm run evolution` / `npm run evolve:dry-run`.
- `tests/loop.test.ts`: 30 tests for the loop (roadmap parsing, phasing, G8 gate, state, diff extraction, source splitting and named-work matching, path resolution, prompt-context building, apply-repair excerpts, fuzzy patch application).
- `evolution/sketches/`: the Drive 1.1.0 `std/*.ai` sketches (future syntax — not compilable by the 0.1.1 compiler; kept as design sketches, not stdlib).

## [0.1.1] — 2026-11-23

Survey fixes (A1–A5), merged locally on `ec2/lang-ailang-improvements`:

- **A1**: `for (x in xs) {...}` over `List<T>` + list literals `[1, 2, 3]`; non-List iteration is `AI0031`.
- **A2**: `aic fmt [--check]`, `aic lint`; `npm test` runs the linter self-tests; shared diagnostic shape `file:line:col: CODE: message`.
- **A5**: retired `sol-emit` (it emitted `// TODO` as every function body); `sol-emit-aigen` is the only emitter.
- **A3**: Int/Float split enforced by the static checker (`AI0032`); no implicit conversions; `Int/Int` is integer division.
- **A4**: `aic build <entry.ai>` — transitive module resolution, project-wide checking, one namespace; circular/missing imports are `AI0033`, duplicate definitions `AI0034`.
