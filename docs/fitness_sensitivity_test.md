## Fitness Sensitivity Test on Lookback Window Length

This document outlines a paper-only ablation study for the evolve scheduler.
It measures how changes to the lookback window length affect fitness scores
across logged job outcomes. Use cios-model with the fallback chain gemini
then groq then openrouter then local. All runs remain on testnet or paper
data. No mainnet, no live orders, and no secrets are involved.

Test vectors cover window sizes 5, 10, 20, and 50. Record success rate
and scheduler high scores for each. Merge only after CI is green and host
gate passes. Keep total word count between 100 and 450. Use plain ASCII.
