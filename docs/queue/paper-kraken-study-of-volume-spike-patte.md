# Paper Kraken Study Of Volume Spike Patte

<!-- drafted by the CIOS dev queue (job #11113, model tier large); merged on green CI, reported -->
## Paper Kraken: Study of volume spike patterns preceding reversals on BTC

This section documents a paper-only analysis of volume spike patterns that precede price reversals on BTC using 2026-Q4 data slices. All work stays within testnet and simulated environments. No mainnet activity, real wallets, keys, or live orders occur at any stage. The study runs through cios-model with the ordered fallback chain of gemini, then groq, then openrouter, and finally local execution when needed.

Kernel components supply the required paper backtesting and fitness logic. Files such as paper_kraken.c, paper_fitness.c, and walkforward.c provide the core routines for regime detection, drawdown checks, and expanding-window validation. The approach measures volume thresholds against subsequent reversal events while enforcing strict paper risk limits and partial-fill models.

Results feed into fitness scoring that penalizes excessive turnover and tail risk. Only changes that pass host gate checks and produce green CI output are accepted. Evidence consists of test logs and the minimal unified diff that introduces the required logic. The document records outcomes from 198 prior job runs to guide future iterations and avoid repeated failure classes.
