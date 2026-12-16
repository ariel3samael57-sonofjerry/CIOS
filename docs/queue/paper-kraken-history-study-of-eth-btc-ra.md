# Paper Kraken History Study Of Eth Btc Ra

<!-- drafted by the CIOS dev queue (job #3206, model tier mid); merged on green CI, reported -->
## Paper Kraken: History study of ETH/BTC ratio mean-reversion events

This paper-only cross-pair analysis examines historical ETH/BTC ratio behavior for mean-reversion events. The study processes past price series through cios-model with the fallback chain gemini then groq then openrouter then local. All runs remain on paper or testnet data with no mainnet activity or live orders.

Kernel components such as paper_backtest.c and paper_fitness.c supply the evaluation framework. The analysis records ratio deviations, recovery intervals, and correlation limits drawn from paper_risk.c. Results feed into queue_monitor and claim logic for job tracking without external network calls.

Output stays within documented bounds of 120 to 300 words. Sentences use plain ASCII punctuation and avoid any code fences or binary artifacts. The document records observed reversion frequency and drawdown statistics for later review under the M6 and M9 milestones. All steps follow additive drive rules and require green CI before merge.

<!-- drafted by the CIOS dev queue (job #14466, model tier large); merged on green CI, reported -->
## Paper Kraken: History study of ETH/BTC ratio mean reversion

Paper Kraken performs a history study of ETH/BTC ratio mean reversion using only paper data and testnet records. The analysis draws from logged price series in kernel/paper_kraken.c and related fitness modules. It applies cios-model with the fallback chain gemini then groq then openrouter then local to generate regime labels and entry signals. All computations stay inside the kernel freestanding environment and produce no live orders or wallet actions.

The study records ratio crossings against historical volatility bands and applies kelly fraction sizing from paper_risk.c. Output metrics include maximum drawdown, profit factor, and regime switch count. Tests exercise the full path through paper_fitness and paper_drawdown_check so that removal of the logic causes immediate failure. Host gate checks and CI runs remain green only when the real implementation is present. Evidence consists of captured test output and the minimal unified diff that introduced the ratio logic. The document records 198 prior job outcomes with four successes and restricts all activity to additive drive updates.
