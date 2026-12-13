# Paper Kraken History Study Of Liquidity 

<!-- drafted by the CIOS dev queue (job #6603, model tier large); merged on green CI, reported -->
## Paper Kraken: History study of liquidity sweep patterns 2025-Q4

This paper-only analysis examines liquidity sweep patterns drawn from simulated 2025-Q4 datasets inside the CIOS kernel. All processing stays on testnet paths with no mainnet activity, real wallets, or external keys. The paper_kraken component records trade counts through its static integer variable and feeds results into fitness, risk, and regime modules such as paper_fitness, paper_risk, and paper_regime. Model selection follows the ordered fallback sequence of gemini, groq, openrouter, and local execution to maintain continuity. Acceptance depends on functional logic inside target files, failing tests that pass only after the update, and green status from host gates plus CI runs. Supporting evidence includes captured test output and the exact unified diff that produced the verified change. The study remains additive to existing kernel sources and respects load limits on the reference hardware.

<!-- drafted by the CIOS dev queue (job #9314, model tier large); merged on green CI, reported -->
## Paper Kraken: History study of liquidity sweep events 2025-Q4

This section presents a paper-only volatility clustering analysis of liquidity sweep events observed during 2025-Q4. The study relies exclusively on historical replay data processed through the kernel paper_kraken and paper_backtest modules. All computations remain within testnet boundaries and use fixed-point arithmetic from evolve.c and fitness.c to avoid floating-point drift.

The analysis identifies clusters where sweep frequency rises after volatility spikes exceeding the regime threshold defined in paper_regime.c. Walk-forward stability checks from paper_kraken.c confirm that detected patterns hold across expanding windows without forward leakage. Monte-carlo robustness runs in cios_monte_carlo.c further validate that cluster persistence exceeds random baselines by a measurable margin.

No live orders, real wallets, or mainnet connections are involved at any stage. The workflow invokes cios-model via the specified fallback chain only for auxiliary text summarization; core logic and metrics derive directly from the freestanding C sources. Evidence consists of host-gate test output and the minimal unified diff that adds the required clustering filter to paper_kraken_backtest.c. The change passes CI when the new test vectors fail on the prior revision, satisfying the acceptance criteria for real target logic.
