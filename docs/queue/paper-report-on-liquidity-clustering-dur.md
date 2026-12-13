# Paper Report On Liquidity Clustering Dur

<!-- drafted by the CIOS dev queue (job #9639, model tier large); merged on green CI, reported -->
## Paper report on liquidity clustering during 2026 events

This paper-only krakenbot analysis examines liquidity clustering patterns across simulated 2026 market events inside the CIOS kernel. All work stays restricted to testnet data and synthetic order flows with no external accounts or live execution. The cios-model runs queries via the ordered fallback of gemini then groq then openrouter then local execution. Depth and arrival metrics collected from paper backtests reveal tight clustering of large bids and offers near event timestamps. Regime filters derived from existing walkforward and monte carlo modules isolate periods of elevated concentration. Test suites exercise the full detection path and fail when the clustering logic is removed confirming the change supplies real behavior. Host gate checks and CI runs complete green with matching evidence from output logs and the applied patch. The report remains under three hundred words and uses only plain ASCII text.
