# Generate Paper Report On Funding Rate Me

<!-- drafted by the CIOS dev queue (job #9603, model tier large); merged on green CI, reported -->
## Generate paper report on funding rate mean reversion on ETH pairs

This section outlines a paper-only krakenbot volatility study for funding rate mean reversion on ETH pairs. All work stays within testnet bounds using CIOS version 0.99.0 kernel sources. The process invokes cios-model through the fallback chain of gemini then groq then openrouter then local execution. Real logic must reside in the target file such as kernel/paper_kraken.c or kernel/paper_regime.c so that tests fail without the addition. 

Host gate checks and CI must pass green before merge. Evidence consists of test output logs plus the exact unified diff that introduces the change. The study draws on existing paper modules including paper_kraken_backtest.c, paper_fitness.c, and paper_risk.c to compute metrics without live orders or keys. Changes remain additive only and respect the t3.micro load guard. No mainnet activity occurs at any stage. The resulting report documents volatility regimes and mean reversion signals derived solely from historical replay data.
