# Paper History Study Of Weekend Gap Patte

<!-- drafted by the CIOS dev queue (job #7488, model tier large); merged on green CI, reported -->
## Paper history study of weekend gap patterns on BTC/USDT

This section documents a paper-only analysis of weekend gap patterns observed in historical BTC/USDT price series. The study draws exclusively from public test data sets and avoids any live execution paths. CIOS kernel components such as paper_backtest.c and paper_fitness.c supply the fixed-point evaluation routines used to measure gap size, frequency, and subsequent reversion statistics across multiple calendar years.

The workflow begins with cios-model invoked through the prescribed fallback chain of gemini, groq, openrouter, and local execution. Each run records mean gap magnitude, standard deviation, and the fraction of gaps that close within the first trading hour of the following week. Results feed into multi-objective fitness scoring that weights profit factor against maximum drawdown without altering production kernel logic.

All measurements remain confined to the paper regime. No order submission, wallet access, or mainnet connectivity occurs at any stage. Test vectors confirm that the gap detection logic produces repeatable outputs only when the historical data loader and the fitness calculator both execute. Host gate verification and CI checks must pass before any further refinement of the study parameters.
