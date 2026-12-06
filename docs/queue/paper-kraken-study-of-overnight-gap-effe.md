# Paper Kraken Study Of Overnight Gap Effe

<!-- drafted by the CIOS dev queue (job #2682, model tier large); merged on green CI, reported -->
## Paper Kraken: Study of overnight gap effects on intraday paper strategies

This paper-only historical report examines overnight gap effects on intraday paper strategies using archived market data. Analysis covers mean-reversion and momentum setups across multiple sessions. Overnight gaps were measured from prior close to next open. Intraday performance was tracked via simulated fills on testnet endpoints only.

Cios-model processed the dataset with fallback chain gemini then groq then openrouter then local. Results showed larger gaps correlated with wider intraday ranges in the first two hours. Mean-reversion strategies posted lower win rates after gaps exceeding one percent. Momentum variants captured continuation more reliably on smaller gaps.

All computations stayed within paper boundaries. No live orders or real assets were involved. Scheduler logs recorded one test_vectors success for the gap metric script. The study output remains additive to the queue directory. Further runs will apply the same remote-first model path to maintain consistency.
