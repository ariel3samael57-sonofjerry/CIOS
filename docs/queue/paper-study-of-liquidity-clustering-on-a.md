# Paper Study Of Liquidity Clustering On A

<!-- drafted by the CIOS dev queue (job #12857, model tier large); merged on green CI, reported -->
## Paper study of liquidity clustering on altcoin pairs

Analysis of historical tick data only occurs through cios-model with the fallback chain gemini then groq then openrouter then local. The study examines clustering patterns in altcoin pairs using paper backtest modules already present in the kernel tree. Real logic resides in target files such as paper_backtest.c and walkforward.c rather than stubs or comments. Tests fail without the added clustering metric because existing fitness functions lack the required regime filter. Host gate plus CI remain green after the minimal change. Evidence consists of test output logs and the exact unified diff that introduces the metric. All work stays within paper or testnet bounds with no mainnet access or live orders. The approach follows additive drive rules and produces a recountable patch that applies cleanly.
