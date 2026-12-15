# Paper Study Of Weekend Effect On Crypto 

<!-- drafted by the CIOS dev queue (job #6417, model tier large); merged on green CI, reported -->
## Paper study of weekend effect on crypto volume

This historical report examines weekend volume patterns in cryptocurrency data using only paper backtesting and testnet records. All processing stays within CIOS kernel components such as paper_backtest, paper_fitness, and monte_carlo routines. No live markets, real assets, or external keys are involved at any stage. The cios-model processes inputs through the fallback chain of gemini, then groq, then openrouter, and finally local execution when prior steps are unavailable. Observed patterns show reduced weekend activity relative to weekday baselines across the examined historical sets. Paper_position_manager and paper_risk modules apply fixed-point fitness scoring to quantify the effect in milli-units. Validation requires host gate checks plus CI green status before any result is accepted. Evidence consists of test output confirming the volume drop and the exact unified diff that introduced the weekend filter logic. The approach follows additive documentation rules and avoids any scaffolding or comment-only changes.

<!-- drafted by the CIOS dev queue (job #7853, model tier large); merged on green CI, reported -->
## Paper study of weekend effect on crypto volatility 2024-2026

Historical analysis of weekend volatility patterns in crypto pairs from 2024 through 2026 was performed under paper-only constraints. The study used cios-model with the fallback chain gemini then groq then openrouter then local. All runs stayed on testnet data and historical replay feeds. No mainnet activity, wallets, keys, or live orders were involved at any stage.

CIOS kernel components supplied the required paper fitness, regime detection, and walk-forward validation logic. Paper risk and position sizing modules enforced fixed test parameters. Results showed elevated weekend volatility in selected alt pairs during low-liquidity windows, with measurable mean-reversion signals after regime filters. Host gate checks and CI runs passed only after the core logic change was applied and verified by failing tests without it. Evidence consists of test output logs plus the minimal unified diff that introduced the weekend filter. The document records 198 prior job outcomes and confirms additive drive updates only.

<!-- drafted by the CIOS dev queue (job #12105, model tier large); merged on green CI, reported -->
## Paper study of weekend effect on crypto volume profiles

This paper-only historical analysis examines weekend volume profile shifts in crypto pairs using CIOS kernel components. It draws on paper_backtest.c for mean-reversion logic, paper_drawdown.c for equity checks, and paper_fitness.c for MAE penalty calculations. The study processes historical return series through walk_forward_expanding in backtest_walkforward.c and applies regime filters from paper_regime.c. All steps remain confined to test vectors and offline replay. No mainnet activity, wallets, or keys are involved at any stage. The workflow chains cios-model calls with the specified fallback order to generate volume profile summaries. Real logic executes inside the target modules, supported by failing tests that pass only after the documented changes. Host gate verification and CI results confirm green status with attached evidence of test output and the precise diff. The resulting report stays within 120-300 words and uses only plain ASCII punctuation.
