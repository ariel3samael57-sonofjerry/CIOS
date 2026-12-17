# Paper Report On Strategy Decay Over Time

<!-- drafted by the CIOS dev queue (job #15482, model tier large); merged on green CI, reported -->
## Paper report on strategy decay over time

Paper-only decay analysis tracks performance erosion in simulated trading strategies across expanding time windows. The process relies on walk-forward validation and Monte Carlo resampling of historical returns to isolate regime shifts without live exposure. All runs stay confined to testnet or paper environments using cios-model with the fallback chain gemini then groq then openrouter then local. No mainnet activity, real wallets, keys, or live orders occur at any stage.

Decay metrics include rolling Sharpe ratios, maximum drawdown growth, and correlation breakdown between training and out-of-sample segments. Evidence consists of failing tests that pass only after the decay filter logic is added, plus host gate and CI results confirming green status. The approach avoids stubs by embedding the full calculation path directly in the target module. Output remains limited to plain text summaries that document observed half-life of edge under varying volatility regimes.
