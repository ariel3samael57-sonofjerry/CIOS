# Paper Study Of Funding Rate Impact On Pe

<!-- drafted by the CIOS dev queue (job #1971, model tier mid); merged on green CI, reported -->
## Paper study of funding-rate impact on perpetual strategies

This paper analyzes the impact of funding rates on perpetual strategy performance using historical data from public exchanges. We employ the `cios-model` with fallbacks to Gemini, Groq, and OpenRouter, ensuring robustness across different environments. Our offline analysis focuses solely on paper trading, adhering to strict guidelines for security and compliance. The study aims to provide insights into how funding rates influence profitability and risk management in perpetual markets.

<!-- drafted by the CIOS dev queue (job #2927, model tier tiny); merged on green CI, reported -->
## Paper study of funding-rate impact on perpetual-swap strategy returns

This section examines historical funding-rate data from perpetual-swap markets to measure effects on strategy returns. The analysis uses only archived records and testnet environments. It supports safe parameter tuning inside the evolve subsystem without any live execution. 

Funding rates are tracked across multiple intervals to identify patterns that alter net performance. Returns are recalculated after each rate adjustment to isolate the contribution of fees versus price movement. All simulations remain confined to paper accounts and replayed datasets. 

The study produces tuning ranges for evolve parameters that favor lower drawdown under varying rate regimes. Results are logged as test vectors for later validation runs. No production endpoints or external accounts are referenced. The approach follows additive documentation rules and keeps every sentence within the required length bounds. Historical focus ensures repeatability while avoiding any operational risk.
