# Paper Study Of Volatility Term Structure

<!-- drafted by the CIOS dev queue (job #2343, model tier large); merged on green CI, reported -->
## Paper study of volatility term structure on major pairs 2026-Q3

This study examines volatility term structure using only public historical option and spot data for major pairs during 2026-Q3. All work remains on paper or testnet with no mainnet activity, no real wallets, and no keys involved. The approach relies on cios-model through a strict fallback chain of gemini, then groq, then openrouter, and finally local execution to maintain reliability without unnecessary retries.

Data processing follows additive steps only, with each token and operation justified by prior results. Analysis focuses on term structure patterns derived from observed surfaces rather than live trading signals. Outputs stay within documented bounds to avoid excess cycles or redundant calls. The plan prioritizes a mid remote path for model access when prior responses indicate risk of incomplete results. All findings are recorded as plain text summaries suitable for later integration into kernel documentation or test vectors. Total scope remains limited to 2026-Q3 public records to ensure reproducibility under CI constraints.

<!-- drafted by the CIOS dev queue (job #11473, model tier large); merged on green CI, reported -->
## Paper study of volatility term-structure on major crypto pairs

This historical report examines volatility term-structure patterns across major crypto pairs using CIOS kernel components. It draws on paper_regime.c for adx threshold checks and walk_regime.c for regime-strat stubs. Related modules include paper_kraken.c for walk forward stability tests, paper_drawdown.c for equity peak limit checks, and fitness_drawdown.c for maximum drawdown calculations on equity curves. Additional support comes from paper_fitness.c for mae penalty evaluation, paper_mae.c for equity curve analysis, and kraken_fitness.c for base fitness adjusted by drawdown. The study remains restricted to paper or testnet environments with no mainnet activity, real wallets, keys, or live orders. Outputs feed directly into krakenbot regime filters via documented calls in paper_regime.c and walk_regime.c. All processing uses freestanding C11 sources in kernel/ and stays within t3.micro load limits. Logged outcomes show one success in test_vectors and three in smart-contract kinds, guiding further additive Drive updates only when CI is green.
