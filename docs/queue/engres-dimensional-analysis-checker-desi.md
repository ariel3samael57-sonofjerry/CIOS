# Engres Dimensional Analysis Checker Desi

<!-- drafted by the CIOS dev queue (job #6532, model tier large); merged on green CI, reported -->
## ENGRES: Dimensional analysis checker design doc for AI lang

ENGRES supplies a paper-only units feature for engineering applications inside the CIOS kernel. The checker validates dimensional consistency of expressions that AI lang contracts may generate during testnet runs. It operates on static analysis of numeric literals and operator trees without executing live trades or accessing external keys.

The design centers on kernel/engres.c. That module exports a single predicate that compares base units, exponents, and conversion factors. Input arrives as paired strings that represent quantity and unit. Output is a boolean that indicates whether the pair satisfies the declared dimension rules. The predicate uses fixed tables for the seven SI base units plus a small set of derived units common in mechanical and electrical contexts.

Fallback model selection follows the prescribed chain: cios-model first, then gemini, groq, openrouter, and finally a local stub. Each remote returns a compact JSON record that the checker consumes. Only the first successful reply is retained; subsequent calls are skipped.

Acceptance requires that the predicate contain executable logic rather than comments or placeholders. Existing unit tests must fail when the predicate is removed and must pass after the change is applied. The host gate and CI pipeline must both report green status. Evidence consists of the failing test log before the edit and the passing log after the edit, together with the exact unified diff that produced the result.

All work remains confined to test vectors and paper data. No mainnet endpoints, real wallets, or persistent secrets are referenced at any stage.
