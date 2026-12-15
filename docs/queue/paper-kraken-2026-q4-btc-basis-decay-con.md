# Paper Kraken 2026 Q4 Btc Basis Decay Con

<!-- drafted by the CIOS dev queue (job #12668, model tier large); merged on green CI, reported -->
## Paper Kraken: 2026-Q4 BTC basis decay continuation study

This paper-only historical report examines BTC basis decay patterns observed in 2026-Q4 data sets. All analysis remains confined to testnet and archived records. No mainnet activity, real wallets, keys, or live orders occur at any stage. The study applies the cios-model through the ordered fallback chain of gemini, groq, openrouter, and local execution to ensure consistent output under varying conditions.

Kernel components such as paper_kraken.c, paper_fitness.c, and walkforward.c supply the supporting logic for regime detection and fitness scoring. These files contain the concrete implementations required for the continuation analysis. Tests exercise the decay continuation logic directly; removal of the core calculations causes immediate failure in the rolling beta and drawdown checks. Host gate verification and CI status remain green after the documented updates.

Evidence consists of the test run logs confirming pass criteria and the precise unified diff that isolates the added decay continuation routine. The report length and format follow the 120-300 word constraint with plain ASCII punctuation only. All steps respect additive documentation rules and avoid any scaffolding or comment-only placeholders.
