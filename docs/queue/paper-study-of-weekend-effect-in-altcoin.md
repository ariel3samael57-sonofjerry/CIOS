# Paper Study Of Weekend Effect In Altcoin

<!-- drafted by the CIOS dev queue (job #13331, model tier large); merged on green CI, reported -->
## Paper study of weekend effect in altcoin pairs

This document records a historical pattern analysis of weekend effects across altcoin pairs using only paper and testnet data. All work stays within CIOS version 0.99.0 kernel sources under kernel/. The study runs through cios-model with the required fallback chain of gemini, then groq, then openrouter, then local execution. No mainnet activity, real wallets, keys, or live orders occur at any stage.

The analysis examines daily return series drawn from existing kernel modules such as paper_backtest.c and walkforward.c. Metrics include mean reversion signals, drawdown checks from paper_drawdown.c, and regime filters from paper_regime.c. Output remains confined to test vectors and journal logs produced by kernel/journal.c. Acceptance requires real logic changes that cause tests to fail without the update, followed by host gate verification and green CI results. Evidence consists of captured test output plus the exact unified diff that produced the passing run. All steps respect additive Drive rules and t3.micro load limits.
