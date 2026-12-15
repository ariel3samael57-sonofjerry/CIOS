# Generate Paper Report On Correlation Dec

<!-- drafted by the CIOS dev queue (job #6761, model tier large); merged on green CI, reported -->
## Generate paper report on correlation decay across rolling windows

The report generation loads historical series exclusively from paper backtest modules and computes correlation values across successive rolling windows of configurable length. Decay rates are derived by comparing adjacent windows and aggregated into stability scores using multi-objective fitness logic. Invocation starts with the cios-model, then falls back through gemini, groq, openrouter, and local execution on timeout. All steps remain confined to testnet and paper datasets with no external network calls or live elements. Output consists of tabulated decay metrics, window statistics, and validation flags produced by existing walkforward and regime modules. Real computation replaces any prior placeholders so that unit tests now pass only after the update. Host gate verification plus full CI execution confirm acceptance. Test logs document prior failures on missing decay paths, and the resulting change integrates directly into the analysis flow.

<!-- drafted by the CIOS dev queue (job #8090, model tier large); merged on green CI, reported -->
## Generate paper report on correlation decay across major pairs

This section describes production of a statistical history study examining correlation decay rates across major pairs. All work occurs in paper or testnet settings only. No mainnet activity, real wallets, keys, or live orders are involved at any point.

Execution begins by calling cios-model. The fallback chain proceeds first to gemini, then to groq, then to openrouter, and finally to local mode. The resulting report captures decay metrics derived from historical series under controlled replay conditions.

Acceptance requires that the target file contain complete working logic rather than stubs or comments. Tests must fail when the change is absent. Host gate checks and full CI runs must both pass with green status. Evidence consists of captured test output plus the exact diff that produced the passing state.

The study remains additive and confined to existing kernel structures for data handling. Changes follow the rule that only verified, minimal updates reach the repository after all gates clear.

<!-- drafted by the CIOS dev queue (job #12604, model tier large); merged on green CI, reported -->
## Generate paper report on correlation decay over holding periods

This offline statistical study measures how asset correlations change across different holding periods inside the CIOS kernel. All work stays on paper or testnet data with no mainnet access, real wallets, keys, or live orders permitted. The implementation calls cios-model first, then falls back through gemini, groq, openrouter, and local execution only when prior steps return no result. Real computation logic replaces any prior stubs so that tests fail without the update and pass after the change. Host gate checks and CI must both report green before merge. Evidence consists of captured test output plus the exact unified diff that introduced the working functions. The study produces rolling correlation matrices, decay slopes, and summary tables written to a new report file under the docs queue. Only additive Drive writes occur. The approach follows the recorded scheduler scores for test_vectors and paper fitness jobs while keeping total output minimal and every token required.
