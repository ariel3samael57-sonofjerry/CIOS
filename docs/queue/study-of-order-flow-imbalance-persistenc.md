# Study Of Order Flow Imbalance Persistenc

<!-- drafted by the CIOS dev queue (job #15202, model tier large); merged on green CI, reported -->
## Study of order-flow imbalance persistence in 2026 flash events

This section records paper historical analysis of order-flow imbalance persistence during simulated 2026 flash events. The work uses only testnet replay data and synthetic order books to refine signals inside the CIOS kernel. No live markets, wallets, or keys are involved at any stage.

Analysis begins with replay of depth snapshots through the paper slippage and vwap modules. Imbalance is measured as the signed difference between aggressive buy and sell volume over fixed windows. Persistence is quantified by the duration an imbalance level remains above a chosen threshold before mean reversion occurs. Results feed the paper fitness and risk budget components to adjust position sizing weights.

Fallback model chain runs as cios-model first, then gemini, groq, openrouter, and local when needed. Each run records equity curves, maximum drawdown, and correlation to regime filters already present in kernel/paper_regime.c. Only changes that produce failing tests without the update and pass host gate plus CI are retained. All outputs remain additive in the Drive and limited to paper metrics.
