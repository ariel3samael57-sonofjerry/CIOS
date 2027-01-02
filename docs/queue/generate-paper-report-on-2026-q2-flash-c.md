# Generate Paper Report On 2026 Q2 Flash C

<!-- drafted by the CIOS dev queue (job #5834, model tier large); merged on green CI, reported -->
## Generate paper report on 2026-Q2 flash crash frequency

This section outlines a historical study of flash crash frequency during 2026 Q2. All work remains limited to paper or testnet environments. No mainnet activity, real wallets, keys, or live orders are involved at any stage.

The report generation uses the cios-model with an explicit fallback chain: gemini first, then groq, then openrouter, and local only as final option. Timeouts trigger immediate failover to the next remote without extending any single call. The process draws from logged job outcomes and scheduler scores for test_vectors and related milestones to select input data sets.

Output stays factual and within 120 to 300 words. Plain ASCII punctuation is required. No code fences or redundant sections appear. The study records observed frequencies, regime indicators, and paper fitness metrics only. Results feed into later validation steps such as walk-forward checks or Monte Carlo runs under the same constraints.
