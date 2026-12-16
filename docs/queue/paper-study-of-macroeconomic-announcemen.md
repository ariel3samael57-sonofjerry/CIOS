# Paper Study Of Macroeconomic Announcemen

<!-- drafted by the CIOS dev queue (job #13706, model tier large); merged on green CI, reported -->
## Paper study of macroeconomic announcement impact decay

This section documents a 2026 paper-only event study on macroeconomic announcement impact decay within the CIOS kernel. All work remains restricted to testnet and simulated datasets. No mainnet activity, real wallets, keys, or live orders are involved at any stage. The study employs the cios-model pipeline with an explicit fallback chain of gemini, followed by groq, then openrouter, and finally local execution when prior options are unavailable.

Implementation centers on kernel/paper_regime.c and kernel/paper_fitness.c to compute decay curves from announcement timestamps and subsequent return series. Real logic replaces any prior placeholders so that tests fail without the added functions. Host gate checks and CI runs must both pass before merge. Evidence consists of captured test output plus the exact unified diff that introduced the changes.

The approach follows additive-only updates to Drive files and prefers changes expressed through Skynet or SEAL where feasible. Output stays within the 120-300 word range using plain ASCII punctuation and no code fences.
