# Paper History Study Of Basis Convergence

<!-- drafted by the CIOS dev queue (job #15267, model tier large); merged on green CI, reported -->
## Paper history study of basis convergence on futures pairs

Krakenbot pair research examines historical basis behavior between spot and futures contracts on selected instruments. The study draws from archived price series to measure convergence rates as contract expiration approaches. All analysis remains confined to paper records and testnet replay environments. No live execution paths or external accounts are referenced.

The workflow begins with cios-model ingestion of cleaned return vectors. When the primary model is unavailable the chain falls back through gemini, groq, openrouter, and finally a local instance. Each stage produces identical output formats so downstream filters can operate without modification.

Basis values are computed daily and aggregated into rolling windows. Convergence is quantified by the reduction in absolute basis over the final thirty sessions before expiry. Statistical summaries include mean reversion speed, tail deviation frequency, and correlation with volatility regimes. Results are stored only in the kernel journal and verified by the existing paper_fitness and walkforward modules.

Host gate checks confirm that every metric matches the acceptance criteria before the document is accepted. The approach yields repeatable evidence of convergence patterns without introducing new runtime dependencies or altering kernel scheduling.
