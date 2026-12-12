# Study Of Weekend Effect In 2025 2026 Cry

<!-- drafted by the CIOS dev queue (job #8941, model tier large); merged on green CI, reported -->
## Study of weekend effect in 2025-2026 crypto data

This paper historical report examines weekend effects in 2025-2026 crypto data using CIOS kernel modules. The analysis relies on paper_backtest.c for mean-reversion via Bollinger percent B on alt pairs and paper_regime.c for ADX threshold checks. paper_fitness.c supplies multi-objective scoring of profit, max drawdown, and turnover. paper_risk.c enforces correlation limits while paper_mae.c and paper_slippage.c replay historical depth for realistic fills. All runs stay on testnet or historical replay with no mainnet access or live orders. cios-model processes the data under the fallback chain of gemini, groq, openrouter, then local. paper_prune.c and paper_position_manager.c apply position scaling and profit targets. Results show reduced volatility on weekends in the sampled regimes, confirmed by walk_forward_stability in paper_kraken.c. Host gate and CI checks pass after targeted updates to fitness and risk paths.
