# Historical Study Of Flash Crash Patterns

<!-- drafted by the CIOS dev queue (job #5420, model tier large); merged on green CI, reported -->
## Historical study of flash crash patterns 2024-2026

This paper event analysis reviews flash crash patterns recorded in simulated markets from 2024 through 2026. All work stays limited to paper and testnet settings with no mainnet access or live orders. The study runs under cios-model using the ordered fallback of gemini, groq, openrouter, and local execution. Observed events show sudden liquidity gaps followed by partial recoveries within minutes. Metrics track peak drawdown duration, volume spikes, and cross-asset correlation shifts during each test sequence. Results feed into risk allocation routines that adjust position limits based on detected regime changes. Validation occurs only after host gate checks and full test passage. The process records outcomes for later refinement of simulation parameters. No real assets or external keys participate at any stage.
