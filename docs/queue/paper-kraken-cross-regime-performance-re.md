# Paper Kraken Cross Regime Performance Re

<!-- drafted by the CIOS dev queue (job #13067, model tier large); merged on green CI, reported -->
## Paper Kraken: Cross-regime performance report on ETH pairs

This paper-only history study extends prior regime analysis to ETH pairs using fixed datasets and walk-forward validation. All runs stay within testnet bounds with no mainnet access, live orders, or external keys. The cios-model processes inputs through the fallback chain of gemini, groq, openrouter, and local execution to maintain continuity when any single provider is unavailable. 

Cross-regime metrics track profit factor, maximum drawdown, and rolling beta stability across identified volatility states. Paper kraken position sizing applies partial profit scaling and correlation checks before each simulated allocation. Evidence consists of failing test cases that pass only after the logic update, plus host gate confirmation and green CI output. The study records 198 prior job outcomes with four successes overall and isolates the ETH subset for targeted refinement. Results remain additive to existing drive files without overwrite.
