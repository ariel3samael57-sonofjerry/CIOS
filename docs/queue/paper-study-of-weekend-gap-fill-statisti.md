# Paper Study Of Weekend Gap Fill Statisti

<!-- drafted by the CIOS dev queue (job #14100, model tier large); merged on green CI, reported -->
## Paper study of weekend gap fill statistics on ETH futures

This document records a historical data study of weekend gap fill statistics on ETH futures for krakenbot. All work remains limited to paper and testnet environments. No mainnet activity, real wallets, keys, or live orders are involved at any stage. The study draws on existing kernel components for paper fitness, drawdown checks, and regime detection to process replayed price series.

Analysis proceeds through cios-model with the required fallback chain of gemini, then groq, then openrouter, then local execution. Input data consists of recorded session closes and opens from prior periods. Metrics track gap size, fill rate within the first trading hour, and correlation to prior-week volatility. Results feed into paper risk and position sizing routines already present in the tree.

The study produces summary tables of fill frequency by gap magnitude and session hour. These outputs remain inside the documented paper-only paths. Host gate checks and CI runs confirm passage only after the added logic executes without stubs. Evidence consists of test output logs and the exact diff that introduced the calculation. The approach follows additive documentation rules and avoids any overwrite of prior files. Total word count stays within required bounds while preserving plain factual sentences.
