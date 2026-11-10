# ai vs TypeScript — Authoring Benchmark

This harness measures a claim, not a language: **can a code-generating model author working code in `ai` v0.1.1 as well as in TypeScript?** The thesis of the language is that its constraints (typed contracts, Result-based inference, structural effects) remove whole bug classes; this benchmark tests whether the same constraints make *authoring* harder or easier.

It is a minimal harness on purpose — six tasks, two languages, a repair loop, withheld tests. It fits in one file per concern so every number it produces can be audited by reading ~600 lines. The percentages printed by `bench:selftest` are **harness test fixtures** — they exercise the pipeline, not evidence about which language performs better. No claim about `ai` vs TypeScript authoring is measured until a live run has been executed.

## What it measures

Each task is given to a model once per language. The model's program is compiled, then run against **hidden behavioral tests** — pass/fail is never based on compilation alone. If a program fails to compile or fails a test, the harness feeds the structured errors and failing cases back to the model for another attempt, up to a bound (default 3). Metrics:

- **first-shot compile rate** — the program compiled on the first try
- **first-shot pass rate** — the program passed every hidden test on the first try
- **overall pass rate** — passed within the repair budget
- **mean attempts to pass** — average attempt count for passed tasks
- **token usage** — from the provider (canned responses report none)

## Design decisions (and why)

- **Behavioral tests, initially withheld.** A benchmark that only checks compilation would favor whichever language's compiler accepts more programs. Tests are never in the prompt up front; during repair, failing cases are revealed to the model, exactly as a test failure would be to a human.
- **Bounded repair, with error feedback.** Real authoring is iterative; the model gets the same structured errors a human would (error code, message, location, suggestion) plus failing test cases. Bounded so "eventually" doesn't hide difficulty. `--attempts N` (default 3) means **N total attempts** — the first submission plus N-1 repairs.
- **Tasks avoid `infer<T>` entirely.** Embedded inference needs a provider; a canned provider would make tasks artificially easy and a live one would pollute authoring metrics with inference nondeterminism. The tasks therefore exercise the language's control flow, typing, and contracts — not its signature feature, which the compiler-test suite already covers.
- **Comparable budgets.** Same model, same temperature (0), same max attempts, same task count.
- **Repair loop, not interactive.** One system prompt describes the language; each attempt is an independent request that includes the previous program and its errors — no conversation state. Temperature 0 keeps runs comparable but does not guarantee identical outputs across providers or runs.

## Usage

Prerequisite: `npm install && npm run build` in the project root.

```bash
# End-to-end self-test against a canned provider — no API key needed.
npm run bench:selftest

# Live run (needs a provider key).
BENCH_API_KEY=... npm run bench
```

Environment variables for live runs:

| Variable | Purpose | Default |
|---|---|---|
| `BENCH_API_KEY` | Provider API key (required for live runs) | — |
| `BENCH_URL` | OpenAI-compatible chat completions endpoint | `https://api.openai.com/v1/chat/completions` |
| `BENCH_MODEL` | Model name | `gpt-4o-mini` |

CLI flags (compose freely):

```bash
node dist/benchmark/run.js --langs ai            # one language only
node dist/benchmark/run.js --tasks majority power  # task subset
node dist/benchmark/run.js --attempts 5           # bigger repair budget
node dist/benchmark/run.js --out results.md       # report path
```

## Files

- `tasks.ts` — the six tasks (majority, is_even, collatz_steps, power, multiply, make_point) and their hidden tests, including notes on what each stresses in `ai` v0.1.1
- `spec-card.ts` — the compact language reference given to the model (same card for every task)
- `provider.ts` — OpenAI-compatible client plus the canned provider used by the self-test
- `harness.ts` — compile / test / repair loop, run report, markdown rendering
- `run.ts` — CLI entry point
- `selftest.ts` — canned end-to-end verification of the whole pipeline
