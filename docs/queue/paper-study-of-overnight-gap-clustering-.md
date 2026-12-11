# Paper Study Of Overnight Gap Clustering 

<!-- drafted by the CIOS dev queue (job #2426, model tier large); merged on green CI, reported -->
## Paper study of overnight gap clustering patterns for krakenbot strategies

This paper study analyzes clustering behavior in overnight price gaps drawn exclusively from public historical datasets. All work remains limited to paper and testnet environments with no mainnet activity, live orders, or real asset exposure. Krakenbot strategy variants are assessed through repeated simulation on archived records to measure gap frequency, size distribution, and temporal grouping across selected pairs. Inference relies on cios-model with the ordered fallback sequence of gemini, groq, openrouter, and local execution. Processing stays inside existing backtest and fitness modules to avoid new dependencies. Output consists of statistical summaries and pattern tables that can be reproduced from the same public sources. Documentation updates follow additive rules only and remain within the 120-300 word range using plain ASCII text.

<!-- drafted by the CIOS dev queue (job #8040, model tier large); merged on green CI, reported -->
## Paper study of overnight gap clustering on ETH/USDT

This paper-only historical report examines overnight gap clustering patterns on ETH/USDT using CIOS kernel components for data ingestion and fitness evaluation. Analysis draws from replay buffers in kernel/observe.c and monte carlo routines in kernel/cios_monte_carlo.c to quantify gap frequency and magnitude across multi-year windows. Position sizing logic integrates paper risk functions from kernel/paper_risk.c and kernel/paper_position_manager.c to adjust exposure based on observed cluster density without live execution.

The study applies cios-model via the fallback chain of gemini then groq then openrouter then local to generate regime labels. Fixed-point fitness scoring from kernel/evolve.c ranks candidate sizing rules by drawdown control and stability metrics. All processing remains confined to test vectors and historical snapshots. Host gate verification and CI checks confirm that changes to analysis parameters produce measurable shifts in reported cluster statistics. Evidence consists of test output logs and the minimal unified diff that introduces the clustering filter. The report supports paper-only position sizing decisions and avoids any mainnet activity.
