# Paper Kraken Historical Volume Impact St

<!-- drafted by the CIOS dev queue (job #9144, model tier large); merged on green CI, reported -->
## Paper Kraken: Historical volume impact study on sizing

This section outlines paper-only research into historical volume effects on position sizing within the risk module. All analysis remains confined to test data and simulated environments. No mainnet activity, real wallets, keys, or live orders are involved at any stage.

The study examines how past volume patterns alter optimal sizing decisions under fixed risk budgets. Inputs derive from replayed market snapshots processed through the kernel's paper backtest paths. Output metrics include adjusted position limits and drawdown projections that feed directly into existing fitness and regime functions.

Implementation requires concrete logic additions to the risk paper files rather than placeholder comments. Tests must demonstrate failure on the unmodified tree and pass only after the targeted change. Verification occurs via host gate checks followed by full CI execution. Evidence consists of captured test logs and the precise diff that produced the green result.

Fallback model routing follows the established chain of gemini, groq, openrouter, and local execution to ensure consistent generation. The resulting document stays within strict length and format limits while delivering usable research output for later integration.
