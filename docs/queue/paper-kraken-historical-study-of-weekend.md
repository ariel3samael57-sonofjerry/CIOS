# Paper Kraken Historical Study Of Weekend

<!-- drafted by the CIOS dev queue (job #12216, model tier large); merged on green CI, reported -->
## Paper Kraken: Historical study of weekend gap clustering on altcoins

This paper-only report examines weekend gap clustering patterns across altcoin price series using CIOS kernel components. All analysis runs on simulated datasets within the paper kraken framework. No mainnet access, live orders, or real wallets are involved at any stage.

The study processes historical return vectors through walk-forward expanding windows and regime filters. Paper kraken backtest modules compute gap statistics, correlation limits, and partial profit scaling under controlled conditions. Metrics include maximum drawdown, Sortino ratios, and expected shortfall derived from equity curves generated in testnet mode only.

Fallback model routing follows the defined chain of gemini, groq, openrouter, and local execution to ensure consistent inference without external dependencies. Results remain confined to internal logs and journal entries. Evidence consists of failing test cases that pass only after logic updates, followed by host gate verification and green CI status. All outputs stay additive and respect load constraints on the target platform.
