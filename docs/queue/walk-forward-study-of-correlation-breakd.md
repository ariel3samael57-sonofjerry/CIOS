# Walk Forward Study Of Correlation Breakd

<!-- drafted by the CIOS dev queue (job #14360, model tier large); merged on green CI, reported -->
## Walk-forward study of correlation breakdown during 2026 flash events

This paper analysis examines correlation breakdowns in 2026 flash events using CIOS kernel components. The study applies walk_forward_expanding from backtest_walkforward.c and batch_walkforward from batch_walkforward.c to historical return series. It measures regime shifts via paper_fitness in paper_fitness.c and regime filters in paper_regime.c. All runs stay within testnet bounds with no live orders or external keys. The cios-model processes inputs through the fallback chain of gemini, groq, openrouter, and local execution. Real logic in the target functions produces failing tests until the walk-forward logic is present. Host gate checks and CI remain green only after the change. Evidence consists of test output logs and the exact unified diff that introduces the correlation metric without stubs. The approach follows additive drive rules and avoids any mainnet exposure.
