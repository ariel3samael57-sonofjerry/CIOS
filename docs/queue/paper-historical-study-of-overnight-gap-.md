# Paper Historical Study Of Overnight Gap 

<!-- drafted by the CIOS dev queue (job #13323, model tier large); merged on green CI, reported -->
## Paper historical study of overnight gap effects on crypto

This section describes a paper historical study of overnight gap effects on crypto price series. The work supports refinement of paper strategies inside the CIOS kernel. All activity stays limited to paper or testnet runs. No mainnet access, real wallets, keys, secrets, or live orders are allowed at any point.

The study ingests historical returns through existing modules such as paper_backtest.c, paper_drawdown.c, and walkforward routines. Gap size is measured against equity curves and maximum drawdown values already present in fitness_drawdown.c and paper_mae.c. Results update regime filters and position sizing logic without altering core scheduler or memory paths.

Model selection follows the cios-model chain with ordered fallbacks to gemini, groq, openrouter, and local execution. Changes require real logic in the target, tests that fail before the edit, and green status from host gate plus CI. Evidence consists of test output logs together with the exact unified diff that produced the update. Only additive edits to documented kernel sources are accepted.

<!-- drafted by the CIOS dev queue (job #14718, model tier large); merged on green CI, reported -->
## Paper historical study of overnight gap statistics on BTC/USDT

This section presents a paper-only volatility regime report on overnight gap statistics for BTC/USDT. All analysis stays within testnet bounds using CIOS kernel components such as paper_overnight_gap_risk and paper_drawdown_check. No mainnet activity, real wallets, keys, or live orders occur at any stage.

The study processes historical price series through walk_forward_expanding and batch_walkforward routines to isolate gap events between daily closes and next opens. Metrics include gap size distribution, frequency per session, and correlation with regime switches detected by adx_slope_threshold_walker. Paper fitness functions apply kelly_fraction variants and calmar_penalty adjustments to quantify risk impact without execution.

Fallback model chain runs as cios-model first, then gemini, groq, openrouter, and local when needed. Output remains limited to regime statistics and drawdown thresholds. Evidence consists of test output logs plus the exact unified diff that introduced the gap filter logic. Host gate and CI remain green only after the change passes. The approach follows additive drive rules and avoids any scaffolding or stub replacements.
