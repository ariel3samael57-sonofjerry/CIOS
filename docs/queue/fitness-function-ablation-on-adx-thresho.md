# Fitness Function Ablation On Adx Thresho

<!-- drafted by the CIOS dev queue (job #7230, model tier large); merged on green CI, reported -->
## Fitness function ablation on ADX threshold sensitivity

This paper-only parameter study examines how changes to the ADX threshold alter multi-objective fitness scores in the CIOS kernel. All work stays on testnet or simulated data with no mainnet access, real wallets, keys, or live orders. The cios-model runs first through gemini, then falls back to groq, openrouter, and local execution if needed. Real logic replaces any prior stubs so that tests fail without the update. Host gate checks and full CI must pass before acceptance. Evidence consists of test output logs plus the exact diff that produced the result. The study records fitness values across threshold steps from 20 to 40 while holding other regime parameters fixed. Outcomes feed directly into paper_regime and paper_fitness modules. Each run logs turnover, max drawdown, and profit factor to allow direct comparison. The process follows additive drive rules and requires green CI status on every merge.
