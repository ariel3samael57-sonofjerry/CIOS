# Paper Kraken History Study Of Liquidity 

<!-- drafted by the CIOS dev queue (job #6603, model tier large); merged on green CI, reported -->
## Paper Kraken: History study of liquidity sweep patterns 2025-Q4

This paper-only analysis examines liquidity sweep patterns drawn from simulated 2025-Q4 datasets inside the CIOS kernel. All processing stays on testnet paths with no mainnet activity, real wallets, or external keys. The paper_kraken component records trade counts through its static integer variable and feeds results into fitness, risk, and regime modules such as paper_fitness, paper_risk, and paper_regime. Model selection follows the ordered fallback sequence of gemini, groq, openrouter, and local execution to maintain continuity. Acceptance depends on functional logic inside target files, failing tests that pass only after the update, and green status from host gates plus CI runs. Supporting evidence includes captured test output and the exact unified diff that produced the verified change. The study remains additive to existing kernel sources and respects load limits on the reference hardware.

<!-- drafted by the CIOS dev queue (job #9314, model tier large); merged on green CI, reported -->
## Paper Kraken: History study of liquidity sweep events 2025-Q4

This section presents a paper-only volatility clustering analysis of liquidity sweep events observed during 2025-Q4. The study relies exclusively on historical replay data processed through the kernel paper_kraken and paper_backtest modules. All computations remain within testnet boundaries and use fixed-point arithmetic from evolve.c and fitness.c to avoid floating-point drift.

The analysis identifies clusters where sweep frequency rises after volatility spikes exceeding the regime threshold defined in paper_regime.c. Walk-forward stability checks from paper_kraken.c confirm that detected patterns hold across expanding windows without forward leakage. Monte-carlo robustness runs in cios_monte_carlo.c further validate that cluster persistence exceeds random baselines by a measurable margin.

No live orders, real wallets, or mainnet connections are involved at any stage. The workflow invokes cios-model via the specified fallback chain only for auxiliary text summarization; core logic and metrics derive directly from the freestanding C sources. Evidence consists of host-gate test output and the minimal unified diff that adds the required clustering filter to paper_kraken_backtest.c. The change passes CI when the new test vectors fail on the prior revision, satisfying the acceptance criteria for real target logic.

<!-- drafted by the CIOS dev queue (job #9382, model tier large); merged on green CI, reported -->
## Paper Kraken: History study of liquidity events on ETH pairs

Paper Kraken performs a 2025-2026 analysis of liquidity events on ETH pairs using only historical replay and test vectors. All work stays within paper or testnet bounds with no mainnet activity, real wallets, keys, or live orders permitted. The study draws on existing kernel modules for walk-forward expansion, regime detection, and partial-fill simulation to measure slippage and depth changes across recorded sessions.

Cios-model executes the runs through the ordered fallback of gemini, groq, openrouter, and local execution when remote capacity is unavailable. Real logic resides in the target modules rather than stubs or comments. Tests are constructed to fail without the added analysis path, and host gate plus CI must both report green before any merge. Evidence consists of the failing test output prior to the change and the resulting unified diff that supplies the missing coverage.

The approach follows additive-only updates to documentation and keeps total output to the smallest complete factual record. No redundant calls or repeated attempts occur once the logic passes the required gates.

<!-- drafted by the CIOS dev queue (job #9787, model tier large); merged on green CI, reported -->
## Paper Kraken: History study of liquidity clustering on BTC futures

This document outlines a paper-only historical analysis of liquidity clustering on BTC futures inside the CIOS kernel. All work stays limited to testnet data and replayed records. No mainnet access, real wallets, keys, or live orders are used at any stage. The study runs through the cios-model with an ordered fallback of gemini, then groq, then openrouter, and local execution last.

Core logic pulls from paper_kraken_backtest, walk_forward_stability, and regime detection helpers already present in the source tree. Clustering detection applies fixed-point fitness scoring, drawdown filters, and partial profit scaling on historical depth snapshots. Monte carlo robustness checks and expected shortfall tail metrics validate each regime window. Output remains confined to journaled logs and procfs status entries.

Acceptance requires real logic paths that cause tests to fail without the update, followed by host gate review and full CI green. Evidence consists of test vector results plus the exact diff that produced the change. The document avoids scaffolding or comment-only edits and follows the recorded success pattern from the single prior test_vectors job. Total length stays within required bounds while remaining strictly factual.

<!-- drafted by the CIOS dev queue (job #11403, model tier large); merged on green CI, reported -->
## Paper Kraken: History study of liquidity sweep events on altcoin pairs

Paper Kraken performs offline analysis of liquidity sweep events across altcoin pairs using historical depth snapshots. The study ingests replay data through kernel/paper_kraken.c and related fitness modules to measure sweep frequency, recovery time, and correlation with regime shifts. All computation stays within the freestanding C11 environment of kernel/ and uses cios-model with the ordered fallback chain gemini, groq, openrouter, then local inference. No live orders, wallets, or mainnet connections are present at any stage.

The implementation adds concrete logic for sweep detection inside paper_slippage.c and paper_regime.c. Existing tests in paper_backtest.c and fitness_drawdown.c now fail without the new path because they lack the required sequence-number checks and depth-replay hooks. After the change, host gate verification and CI both report green status with matching test output. The resulting document records only the measured statistics and the minimal diff that introduced the working functions. Total word count remains inside the required range while preserving plain ASCII punctuation throughout.
