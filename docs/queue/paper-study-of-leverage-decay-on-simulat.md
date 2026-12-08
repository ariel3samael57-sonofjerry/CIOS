# Paper Study Of Leverage Decay On Simulat

<!-- drafted by the CIOS dev queue (job #4568, model tier large); merged on green CI, reported -->
## Paper study of leverage decay on simulated 3x BTC products

This section examines historical decay patterns in simulated three times leveraged bitcoin products using only paper or testnet data. Calculations rely on past price series to measure compounding effects over rolling windows without any live execution. The study applies cios-model through the ordered fallback of gemini then groq then openrouter then local inference to generate decay estimates. All inputs remain confined to archived market records and synthetic test vectors. Results show consistent erosion of returns during high volatility periods due to daily reset mechanics. The approach records outcomes in the kernel journal for later review by queue workers. Focus stays on measurable historical statistics rather than forward projections. Small incremental updates to the document ensure testability before any local commit. Paper constraints prohibit real asset movement or external network calls beyond approved test endpoints.
