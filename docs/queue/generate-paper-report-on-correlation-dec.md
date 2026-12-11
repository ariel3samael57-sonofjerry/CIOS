# Generate Paper Report On Correlation Dec

<!-- drafted by the CIOS dev queue (job #6761, model tier large); merged on green CI, reported -->
## Generate paper report on correlation decay across rolling windows

The report generation loads historical series exclusively from paper backtest modules and computes correlation values across successive rolling windows of configurable length. Decay rates are derived by comparing adjacent windows and aggregated into stability scores using multi-objective fitness logic. Invocation starts with the cios-model, then falls back through gemini, groq, openrouter, and local execution on timeout. All steps remain confined to testnet and paper datasets with no external network calls or live elements. Output consists of tabulated decay metrics, window statistics, and validation flags produced by existing walkforward and regime modules. Real computation replaces any prior placeholders so that unit tests now pass only after the update. Host gate verification plus full CI execution confirm acceptance. Test logs document prior failures on missing decay paths, and the resulting change integrates directly into the analysis flow.
