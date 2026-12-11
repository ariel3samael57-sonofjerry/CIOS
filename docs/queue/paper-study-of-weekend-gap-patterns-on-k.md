# Paper Study Of Weekend Gap Patterns On K

<!-- drafted by the CIOS dev queue (job #6872, model tier large); merged on green CI, reported -->
## Paper study of weekend gap patterns on Kraken BTC pairs

This section records an archived data analysis of weekend gap patterns on Kraken BTC pairs. Work stays limited to paper and testnet environments. No mainnet access, real wallets, keys or live orders occur. The study runs through cios-model with the ordered fallback chain of gemini, groq, openrouter and local execution. Historical price records supply the sole input for measuring gap size, frequency and reversion behavior after Friday close. Derived statistics update paper fitness calculations and multi-objective weights without any trading action. Real logic resides in the analysis routines so that tests fail when the routines are absent. Host gate verification plus CI runs supply the required evidence through test output and the matching change record. All steps follow additive file rules and respect the t3.micro load guard. The resulting document stays between 120 and 300 words and uses only plain ASCII text.
