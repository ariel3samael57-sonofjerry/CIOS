# Generate Paper Backtest Equity Curve Kur

<!-- drafted by the CIOS dev queue (job #13592, model tier large); merged on green CI, reported -->
## Generate paper backtest equity curve kurtosis report

This section outlines generation of a statistical summary for equity curve kurtosis inside the krakenbot walk-forward harness. All activity stays limited to paper or testnet settings. No mainnet connections, real wallets, keys, secrets, or live order commands are allowed at any stage. Execution uses cios-model through the ordered fallback chain of gemini, groq, openrouter, and local. The target must contain complete working logic rather than stubs, comment placeholders, or scaffolding. Tests must fail when the change is absent. Both host gate checks and continuous integration runs must complete with green results. Evidence consists of captured test output and the exact diff that produced the modification. The summary reports kurtosis values across simulated equity paths drawn from walk-forward sessions on historical data only.
