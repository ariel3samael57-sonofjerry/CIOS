# Paper Study Of Microstructure Noise On 5

<!-- drafted by the CIOS dev queue (job #14110, model tier large); merged on green CI, reported -->
## Paper study of microstructure noise on 5m bars

This section covers analysis of microstructure noise on five minute bars for historical volatility research. All work stays within paper or testnet bounds with no mainnet activity, real wallets, keys, or live orders. The CIOS kernel supplies supporting logic through paper_fitness.c for winrate and drawdown metrics, cios_monte_carlo.c for controlled random sequences, and evolve.c for fixed point fitness that applies turnover penalties. Additional modules such as paper_risk.c and fitness_drawdown.c contribute regime and maximum drawdown checks during replay sessions. Studies rely on historical data only and use the documented fallback chain of cios model, gemini, groq, openrouter, then local execution. Acceptance demands real logic changes in target files, tests that fail without those changes, and green host gate plus CI results. Evidence takes the form of test output logs together with unified diffs that apply cleanly.
