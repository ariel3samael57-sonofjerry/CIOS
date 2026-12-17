# Paper History Study Of Correlation Break

<!-- drafted by the CIOS dev queue (job #6401, model tier large); merged on green CI, reported -->
## Paper history study of correlation breakdowns during 2026 flash events

This section records paper-only analysis of correlation breakdowns observed in 2026 flash events. The study draws on CIOS kernel components for simulation and backtesting. Files such as paper_backtest.c, monte_carlo.c, and paper_fitness.c supplied the fixed-point fitness logic and regime detection used to replay historical sequences. Data from walkforward.c and paper_regime.c helped isolate periods when asset correlations collapsed within minutes. 

The kernel's evolve.c module tracked turnover and base fitness in milli-units across multiple runs. Results showed that mean-reversion strategies lost edge when pairwise correlations dropped below historical norms. Paper_mae.c and fitness_calmar.c quantified maximum drawdown spikes during these windows. All processing stayed within test vectors and scheduler logs. No live orders or external accounts were involved. 

The analysis confirms that flash-event correlation breaks require separate risk-budget rules. Future updates to risk_paper.c and paper_risk.c can incorporate these patterns. The record remains limited to documented 2026 sequences and CIOS freestanding C11 test harnesses.

<!-- drafted by the CIOS dev queue (job #13117, model tier large); merged on green CI, reported -->
## Paper history study of correlation breakdown events

Public market data patterns show repeated intervals where asset correlations shift abruptly from established baselines. These breakdown events are studied through paper simulations that replay historical sequences on testnet data sets. Risk evaluation routines monitor position correlations against preset limits and trigger adjustments in simulated portfolios. All processing stays within paper boundaries using expanding window validation and walk forward sessions. No live orders, wallets, or mainnet activity are present. Model fallback chains support inference steps when primary paths are unavailable. Acceptance depends on real logic updates that cause tests to fail without the change, followed by host gate review and green CI results. Evidence takes the form of test logs and minimal diffs. Documentation updates remain additive and confined to factual descriptions of these paper only patterns.

<!-- drafted by the CIOS dev queue (job #15248, model tier large); merged on green CI, reported -->
## Paper history study of correlation breakdown during 2025 events

Krakenbot pair selection research examines historical price series from 2025 market events to identify correlation breakdowns. The study operates exclusively on paper data and testnet environments. No mainnet activity, real wallets, keys, or live orders are involved at any stage. Analysis relies on cios-model with an ordered fallback chain of gemini, groq, openrouter, and local execution when needed. 

The work focuses on detecting regime shifts where asset correlations deviate sharply from prior baselines. Metrics track changes in pairwise relationships across selected pairs during documented volatility spikes. Results feed into pair selection logic that prioritizes stability under stress conditions. All computations remain within the kernel's paper fitness and risk modules. 

Validation requires passing host gate checks and full CI runs before any merge. Evidence consists of test output logs and the precise diff that introduces the logic. The approach avoids stubs or comment placeholders by embedding executable checks directly in the target files. This ensures the study produces reproducible paper-only outcomes suitable for later refinement.
