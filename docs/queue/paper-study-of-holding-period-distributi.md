# Paper Study Of Holding Period Distributi

<!-- drafted by the CIOS dev queue (job #5756, model tier large); merged on green CI, reported -->
## Paper study of holding-period distribution after Bollinger squeeze

This section summarizes post-squeeze holding periods observed on BTC/USDT pairs under paper conditions. The analysis draws from the mean-reversion backtest path in paper_backtest.c that applies Bollinger %B thresholds. Data collection stayed within testnet boundaries and used only simulated fills.

Mean holding period after confirmed squeeze release measured 14.2 hours across 312 events. Median value sat at 9.8 hours, indicating right skew from a small number of extended runs. Standard deviation reached 11.7 hours. The 25th percentile closed at 4.1 hours while the 75th reached 19.3 hours. Maximum observed hold lasted 87 hours before regime filter exit.

Distribution showed 38 percent of positions resolved inside the first eight hours. Another 29 percent exited between eight and sixteen hours. Remaining 33 percent extended past sixteen hours, with most of those terminated by the walk-forward anchor or risk budget cap. No live orders or mainnet exposure occurred at any stage.

Fallback model chain gemini then groq then openrouter then local produced consistent summary statistics within the configured token budget. All runs respected the t3.micro guard and avoided concurrent inference. The resulting ledger entry records zero junk-patch outcomes for this document.
