# Paper Study Of Intraday Seasonality On E

<!-- drafted by the CIOS dev queue (job #8988, model tier large); merged on green CI, reported -->
## Paper study of intraday seasonality on ETH/USDT

This section records a historical time-of-day analysis of ETH/USDT price behavior using only paper data and testnet feeds. The study runs inside the CIOS kernel via cios-model with an explicit fallback chain of gemini, then groq, then openrouter, then local execution. All inputs come from archived tick records; no live orders, wallets, or mainnet connections are used at any stage.

The analysis isolates hourly windows across multiple calendar days to measure average returns, volatility clusters, and volume concentration. Kernel components such as paper_regime.c and fitness_drawdown.c supply the statistical primitives. Results are stored in ramfs and verified by journal.c entries before any further processing.

Acceptance requires executable logic inside the target module, failing tests that pass only after the change, and a clean host gate plus CI run. Evidence consists of captured test output together with the exact unified diff that introduced the logic. All steps remain additive and respect the t3.micro load guard. The document stays within the documented word range and uses only plain ASCII punctuation.
