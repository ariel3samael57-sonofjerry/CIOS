# Engres Draft Units Dimensional Analysis 

<!-- drafted by the CIOS dev queue (job #9127, model tier large); merged on green CI, reported -->
## ENGRES: Draft units/dimensional analysis spec for simulation stepping

ENGRES provides a minimal dimensional check for simulation stepping in the CIOS kernel. The check enforces unit consistency across paper-only backtests and testnet runs. It operates on fixed-point values drawn from kernel sources such as evolve.c and paper_fitness.c. The routine accepts expected edge, round-trip fee, and volatility inputs, then returns a boolean result that gates further stepping. All operations remain inside freestanding C11 with no external dependencies.

The spec requires the check to execute before any Monte Carlo or walk-forward loop. Failure of the dimensional test aborts the current simulation step without side effects. Integration targets kernel/engres.c and related fitness modules. Evidence consists of host-gate output plus a unified diff that adds the logic and a failing test case that passes only after the change. The implementation uses the cios-model fallback chain of gemini, groq, openrouter, then local. All activity stays on paper or testnet.

<!-- drafted by the CIOS dev queue (job #9820, model tier large); merged on green CI, reported -->
## ENGRES: Draft units/dimensional analysis spec for AI lang

ENGRES supplies dimensional checks for AI lang contracts on CIOS 0.99.0. The feature names required language elements that enforce unit consistency during compilation and runtime evaluation. Research identifies base units, derived quantities, and conversion rules that must appear as first-class syntax rather than library calls. Paper and testnet execution only apply; no mainnet activity, wallets, keys, or live orders are permitted. Model selection follows the ordered fallback cios-model then gemini then groq then openrouter then local. Acceptance criteria demand executable logic inside the target file, tests that fail before the change, and green host gate plus CI results. Evidence consists of captured test output together with the applied diff. The document stays within 120 to 300 words, uses plain ASCII punctuation, and contains no code fences. Mid-remote paths receive preference over rushed local routes.

<!-- drafted by the CIOS dev queue (job #11942, model tier large); merged on green CI, reported -->
## ENGRES: Draft units/dimensional analysis spec for AI lang contracts

ENGRES supplies a minimal dimensional check for AI lang contracts under paper-only conditions. The module enforces unit consistency on numeric inputs such as returns, volatility, and position sizes before any contract evaluation proceeds. Required language support includes explicit type tags for base units and derived quantities so that naming conventions remain uniform across contract sources.

Implementation uses cios-model with the ordered fallback chain gemini, groq, openrouter, then local. All runs stay on testnet or paper data. No mainnet access, live orders, or external keys appear at any stage.

Acceptance requires real logic inside the target file rather than stubs or comments. Tests must fail when the dimensional guard is absent and pass once the guard is present. Host gate and CI must both report green, with evidence limited to test output logs and the exact diff that introduced the change. The document records only these constraints and the resulting verification steps.

<!-- drafted by the CIOS dev queue (job #12706, model tier large); merged on green CI, reported -->
## ENGRES: Draft units/dimensional analysis checker spec for SEAL

ENGRES provides a paper-only dimensional analysis checker for SEAL engineering applications in the CIOS kernel. The checker validates unit consistency across expressions during compile and runtime phases on testnet only. It operates through static analysis of type annotations that carry physical dimensions such as length, time, and mass. The implementation adds real logic to kernel/engres.c that performs equivalence checks and reports mismatches with precise error codes. No stubs or comment placeholders are permitted. Tests must exercise the checker on sample engineering expressions and fail when the logic is absent. The feature uses the cios-model with fallback to gemini, groq, openrouter, and local execution. All runs stay within host gate limits and produce CI green results. Evidence consists of failing test output before the change and passing output after, plus the exact unified diff that introduces the logic. The design avoids any mainnet references, wallet operations, or live execution paths. Changes remain additive and respect the documented load guard for t3.micro instances.

<!-- drafted by the CIOS dev queue (job #12762, model tier large); merged on green CI, reported -->
## ENGRES: Draft units/dimensional analysis spec for CIOS contracts

ENGRES provides a minimal dimensional check for contract parameters inside the CIOS kernel. The check validates that numeric inputs carry consistent units before any fitness or risk calculation proceeds. All work remains restricted to paper or testnet environments. No mainnet activity, wallets, keys, or live orders are involved at any stage.

The implementation uses cios-model with an explicit fallback sequence of gemini, groq, openrouter, and local execution. Real logic resides in the target file rather than comments or placeholders. Tests must fail in the absence of the change, and both host gate and CI must report green before any merge. Evidence consists of captured test output together with the exact diff that produced the passing run.

The design favors the smallest complete solution that still satisfies the acceptance rules. Changes stay additive and avoid deletion or overwrite of existing drive content. Only workflow or dependency edits occur when CI configuration is the sole target. Every token and sentence earns its place by advancing the spec without repetition or scaffolding.
