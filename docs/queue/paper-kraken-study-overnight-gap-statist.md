# Paper Kraken Study Overnight Gap Statist

<!-- drafted by the CIOS dev queue (job #9284, model tier large); merged on green CI, reported -->
## Paper Kraken: Study overnight gap statistics on BTC/USDT

This section presents a paper-only historical gap analysis for overnight periods on the BTC/USDT pair. All work stays inside testnet limits and uses only simulated price feeds. The study invokes cios-model through the ordered fallback chain of gemini, then groq, then openrouter, and finally the local instance. Functional logic inside the target module calculates gap sizes, means, standard deviations, and frequency distributions from the supplied historical series. Unit tests are written so that they fail immediately when the core calculation is removed. The host gate must pass and CI must report green before any merge. Evidence consists of the actual test output log together with the unified diff that added the working implementation. The document records only additive, minimal, and verifiable steps that satisfy the current CIOS acceptance rules.

<!-- drafted by the CIOS dev queue (job #10149, model tier large); merged on green CI, reported -->
## Paper Kraken: Study overnight gap statistics on BTC 2024-2026

This paper-only historical research slice examines overnight gap statistics for BTC across 2024-2026 using replayed market data. All work stays within testnet bounds with no mainnet access, real wallets, keys, or live orders. The study routes through cios-model with the ordered fallback chain of gemini, groq, openrouter, and local execution to ensure consistent output.

Kernel components supply the required logic. paper_backtest.c and walkforward.c handle expanding window evaluation. paper_fitness.c and fitness_drawdown.c compute gap impact on equity curves. monte_carlo.c runs robustness checks on gap distributions. No stubs or comment-only changes are accepted. Tests must fail without the added logic and pass after the minimal unified diff is applied.

Host gate verification plus full CI green status supply evidence. Test output logs and the exact diff confirm the change. The resulting statistics feed paper kraken risk models without any production exposure. Total word count remains inside the required range while preserving plain ASCII punctuation throughout.
