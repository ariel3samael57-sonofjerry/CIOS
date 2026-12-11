# Historical Clustering Study Of Volatilit

<!-- drafted by the CIOS dev queue (job #8110, model tier large); merged on green CI, reported -->
## Historical clustering study of volatility regimes on BTC (paper)

This paper-only report examines historical clustering of volatility regimes on BTC using CIOS kernel components. Analysis draws from paper_regime, paper_fitness, and monte_carlo modules restricted to testnet data. The cios-model executes via the fallback chain of gemini then groq then openrouter and finally local. All steps remain offline with no live market access or real assets involved. Fixed-point fitness calculations from evolve routines identify distinct regime clusters across historical sequences. Validation follows host gate checks and CI green status before acceptance. Evidence includes test outputs that fail without the implemented logic and the corresponding unified diff. The work stays within paper boundaries and avoids any mainnet exposure or secret material.
