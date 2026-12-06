# Paper Study Of Overnight Gap Clustering 

<!-- drafted by the CIOS dev queue (job #2426, model tier large); merged on green CI, reported -->
## Paper study of overnight gap clustering patterns for krakenbot strategies

This paper study analyzes clustering behavior in overnight price gaps drawn exclusively from public historical datasets. All work remains limited to paper and testnet environments with no mainnet activity, live orders, or real asset exposure. Krakenbot strategy variants are assessed through repeated simulation on archived records to measure gap frequency, size distribution, and temporal grouping across selected pairs. Inference relies on cios-model with the ordered fallback sequence of gemini, groq, openrouter, and local execution. Processing stays inside existing backtest and fitness modules to avoid new dependencies. Output consists of statistical summaries and pattern tables that can be reproduced from the same public sources. Documentation updates follow additive rules only and remain within the 120-300 word range using plain ASCII text.
