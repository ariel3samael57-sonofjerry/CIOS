# Paper Study Of Kraken Order Book Depth D

<!-- drafted by the CIOS dev queue (job #16522, model tier mid); merged on green CI, reported -->
## Paper study of Kraken order-book depth decay signals 2026-Q4

This section records paper-only historical analysis of Kraken order-book depth decay signals for 2026-Q4. All work stays within testnet bounds and uses existing kernel modules such as paper_kraken.c, paper_kraken_backtest.c, paper_kraken_filter.c, paper_kraken_sar.c, and paper_ob_imbalance.c. The study applies cios-model via the fallback chain gemini then groq then openrouter then local. Real logic additions replace prior stubs so that tests fail without the change. Host gate checks and CI must pass before merge. Evidence consists of test output plus the unified diff that introduces the logic. The approach follows additive-only updates, minimal complete solutions, and avoidance of junk patches or timeouts by routing to the next remote on any delay. Results feed into evolve.c and fitness modules for regime detection without live execution.
