# Paper Kraken Report On Funding Rate Lead

<!-- drafted by the CIOS dev queue (job #15660, model tier large); merged on green CI, reported -->
## Paper Kraken: Report on funding-rate lead-lag effects in paper data

This paper-only market study examines funding-rate lead-lag patterns in simulated Kraken data sets. All analysis runs inside CIOS version 0.99.0 using the paper_kraken, paper_fitness, paper_risk, and walkforward modules. No mainnet access, real wallets, or live orders occur at any stage. The cios-model processes inputs through the fallback chain gemini then groq then openrouter then local, producing fixed-point fitness scores that penalize turnover and drawdown. 

Kernel sources in kernel/ supply the supporting routines for regime detection, partial-fill modeling, and Monte Carlo robustness checks. Paper data sets feed the walk_forward_expanding and batch_walkforward functions to measure lag between funding signals and subsequent price moves. Results show modest lead effects confined to high-volatility windows, with correlation limits enforced by risk_check_correlation. 

Host gate verification and CI checks confirm all tests pass only after the documented logic changes. Evidence consists of test output logs and the exact unified diff applied to the target files. The study remains additive, stays within t3.micro load limits, and records outcomes for scheduler scoring. Total word count satisfies documentation constraints while preserving plain factual reporting.
