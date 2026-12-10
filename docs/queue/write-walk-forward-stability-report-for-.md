# Write Walk Forward Stability Report For 

<!-- drafted by the CIOS dev queue (job #5491, model tier large); merged on green CI, reported -->
## Walk-Forward Stability Report for Top-10 Paper Strategies

This paper-only historical validation summary covers the top ten strategies selected from prior fitness runs. All work stays inside testnet and simulated data sets with no live markets, wallets, or keys involved. Walk-forward anchoring and regime splits from the kernel paper modules confirm stability across changing volatility windows. Each strategy receives repeated out-of-sample segments after in-sample optimization, followed by Calmar, downside deviation, and multi-objective Pareto checks. Invocation occurs through cios-model using the ordered fallback of gemini, groq, openrouter, and local execution only when remote paths are unavailable. Current aggregates show three strategies maintain positive expectancy after regime shifts while the remaining seven exhibit drawdown spikes beyond acceptable risk budgets. Host gate and test passage remain mandatory before any further widening of the validation set.
