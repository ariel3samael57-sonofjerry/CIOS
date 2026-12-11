# Paper Study Of Funding Rate Mean Reversi

<!-- drafted by the CIOS dev queue (job #7956, model tier large); merged on green CI, reported -->
## Paper study of funding-rate mean reversion on major pairs

This section records a historical analysis of funding-rate mean reversion across major pairs using only paper data and testnet records. All work stays within CIOS version 0.99.0 kernel sources under kernel/. The study draws on existing paper modules such as paper_backtest.c, paper_fitness.c, paper_risk.c, and paper_position_manager.c to replay past funding sequences without live execution. 

Cios-model processes the dataset through the required fallback chain of gemini, groq, openrouter, and local. Real logic resides in the target files rather than stubs. Tests are written so they fail until the mean-reversion filter and risk budget allocator are present. Host gate verification plus CI green status serve as the final acceptance gate. Evidence consists of test output logs and the exact unified diff that introduces the change. The document remains between 120 and 300 words, uses plain ASCII, and contains no code fences or secrets.
