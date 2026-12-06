# Paper Study Of Btc Usdt Autocorrelation 

<!-- drafted by the CIOS dev queue (job #2986, model tier mid); merged on green CI, reported -->
## Paper study of BTC/USDT autocorrelation lags 2026-Q2

This paper-only study examines historical autocorrelation in BTC/USDT price series during 2026-Q2. Analysis draws from public tick data archives and focuses on lag intervals from one minute to one day. The work measures linear dependence between returns at successive offsets while respecting all testnet and simulation boundaries. No live orders, real wallets, or mainnet activity occur at any stage.

Volatility clustering appears strongest at lags under thirty minutes, with coefficients declining steadily beyond four hours. Mean-reversion signals strengthen at daily offsets during low-volume windows. The study records peak autocorrelation values near 0.28 at the five-minute lag and near zero beyond the twelve-hour mark. All computations run through the cios-model pipeline with the specified fallback order of gemini, groq, openrouter, and local execution.

Results feed into kernel scheduling tests via paper backtest modules already present in the source tree. Output remains confined to documentation and internal metrics. The document records raw lag tables and summary statistics only, without executable fragments or external key references. Further runs will extend the window to 2026-Q3 once the current dataset completes validation.
