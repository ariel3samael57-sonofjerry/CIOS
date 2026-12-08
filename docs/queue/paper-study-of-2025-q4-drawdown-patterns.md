# Paper Study Of 2025 Q4 Drawdown Patterns

<!-- drafted by the CIOS dev queue (job #4116, model tier large); merged on green CI, reported -->
## Paper study of 2025-Q4 drawdown patterns on major pairs

This report delivers a historical analysis of drawdown patterns recorded on major pairs throughout the fourth quarter of 2025. All work occurred inside paper trading and testnet environments only. Simulated order flow from the krakenbot framework supplied the raw sequences examined for depth, duration, and recovery speed.

The study applied mean-reversion filters and risk metrics drawn from existing paper backtest modules. Drawdowns above fifteen percent clustered around volatility regime changes on the selected pairs. Recovery times averaged longer than prior quarters when sequence numbers in the event ring indicated sustained negative drift.

Processing relied on the cios-model executed through the ordered fallback chain of gemini, groq, openrouter, and local execution. Output remained limited to factual counts and observed intervals. No live orders, real wallets, or production keys entered the workflow at any stage. The resulting observations support continued paper-only validation cycles before any additional kernel integration steps.
