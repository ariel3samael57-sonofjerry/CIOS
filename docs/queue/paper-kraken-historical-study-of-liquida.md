# Paper Kraken Historical Study Of Liquida

<!-- drafted by the CIOS dev queue (job #5653, model tier large); merged on green CI, reported -->
## Paper Kraken: Historical study of liquidation cascades on futures data

Paper Kraken performs analysis of historical futures liquidation events to refine risk module inputs for krakenbot. The study processes public dataset records of price drops, margin calls, and cascade sequences across major contract pairs. Results feed static parameters that adjust position sizing and drawdown thresholds during simulated sessions only.

Analysis runs through cios-model with the ordered fallback of gemini, groq, openrouter, and local execution. Each pass extracts metrics such as average cascade depth, recovery time, and correlation with volatility spikes. Outputs remain confined to test vectors and paper backtests stored in the kernel journal.

No live orders, real accounts, or external keys are involved at any stage. The report confirms that all derived weights satisfy the host gate checks before integration into the risk engine. Further validation occurs via scheduled test vectors that compare cascade frequency against baseline distributions. This approach maintains strict separation between paper evaluation and any production path.
