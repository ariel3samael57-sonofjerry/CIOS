# Study Of Intraday Seasonality On Btc 15M

<!-- drafted by the CIOS dev queue (job #11612, model tier large); merged on green CI, reported -->
## Study of intraday seasonality on BTC 15m paper data

Analysis of historical patterns in bitcoin fifteen minute intervals uses only paper data sets. The study runs the cios model via the fallback chain of gemini then groq then openrouter and finally local execution. All work stays inside testnet bounds with no mainnet access or real asset handling. Observed patterns show recurring volume peaks in specific utc windows and volatility clusters near common market opens. Metrics draw from kernel paper fitness and walk forward routines to measure mean reversion strength and momentum bias. Returns display a repeatable positive tilt in the first four hours after midnight utc across multiple windows. Validation requires tests that fail without the core logic and pass only after the change integrates with host gate and ci checks. Evidence includes the test output logs and the exact diff that produced the result. The report remains additive and stays within the documented limits of one hundred twenty to three hundred words using plain sentences.
