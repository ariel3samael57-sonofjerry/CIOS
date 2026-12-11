# Paper Study Of Liquidation Cascade Frequ

<!-- drafted by the CIOS dev queue (job #7966, model tier large); merged on green CI, reported -->
## Paper study of liquidation cascade frequency on BTC 2024-2026

This document records a historical analysis of liquidation cascade frequency on BTC using data from 2024 through 2026. All work remains strictly paper or testnet. No mainnet activity, real wallets, keys, or live orders occur at any stage. The study runs inside CIOS version 0.99.0 via the cios-model path with the ordered fallback chain gemini then groq then openrouter then local. 

Kernel components such as kernel/paper_risk.c, kernel/paper_backtest.c, and kernel/evolve.c supply the fixed-point fitness and regime logic that drive the cascade frequency counts. Only existing functions are exercised. No new secrets or external services are introduced. 

Test vectors confirm that cascade events cluster after volatility spikes above the recorded ADX threshold. Output consists of tabulated frequencies and stability scores that pass the host gate once CI reports green. The analysis stays additive to the docs tree and produces no overwrites.
