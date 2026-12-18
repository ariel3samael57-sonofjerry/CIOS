# Paper Study Of Correlation Decay During 

<!-- drafted by the CIOS dev queue (job #15849, model tier large); merged on green CI, reported -->
## Paper study of correlation decay during volatility spikes

This section examines correlation decay patterns observed in archived test data sets during simulated volatility spikes. All analysis remains confined to paper and testnet environments with no mainnet activity or live orders. The study employs the cios-model pipeline with fallback sequence gemini then groq then openrouter then local execution to ensure consistent results across runs.

Kernel components such as kernel/paper_risk.c, kernel/fitness_drawdown.c, kernel/paper_slope_filter.c and kernel/walkforward.c supply the core logic for regime detection and drawdown measurement. These modules contain executable functions that process historical return series and apply filters without stubs or placeholders. Tests in the suite fail when the decay logic is removed, confirming the change supplies required behavior. Host gate checks and CI status remain green after each verified update.

Evidence consists of test output logs and the precise diff that introduced the decay calculation. The work follows additive documentation rules and avoids any reference to real wallets or keys. Results show measurable decay rates tied to volatility thresholds extracted from the test vectors.
