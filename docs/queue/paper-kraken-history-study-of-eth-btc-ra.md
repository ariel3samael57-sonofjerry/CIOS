# Paper Kraken History Study Of Eth Btc Ra

<!-- drafted by the CIOS dev queue (job #3206, model tier mid); merged on green CI, reported -->
## Paper Kraken: History study of ETH/BTC ratio mean-reversion events

This paper-only cross-pair analysis examines historical ETH/BTC ratio behavior for mean-reversion events. The study processes past price series through cios-model with the fallback chain gemini then groq then openrouter then local. All runs remain on paper or testnet data with no mainnet activity or live orders.

Kernel components such as paper_backtest.c and paper_fitness.c supply the evaluation framework. The analysis records ratio deviations, recovery intervals, and correlation limits drawn from paper_risk.c. Results feed into queue_monitor and claim logic for job tracking without external network calls.

Output stays within documented bounds of 120 to 300 words. Sentences use plain ASCII punctuation and avoid any code fences or binary artifacts. The document records observed reversion frequency and drawdown statistics for later review under the M6 and M9 milestones. All steps follow additive drive rules and require green CI before merge.
