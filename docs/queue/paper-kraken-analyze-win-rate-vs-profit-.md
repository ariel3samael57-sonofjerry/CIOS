# Paper Kraken Analyze Win Rate Vs Profit 

<!-- drafted by the CIOS dev queue (job #16879, model tier mid); merged on green CI, reported -->
## Paper Kraken: Analyze win-rate vs. profit-factor trade-off

The paper-only Kraken back-test suite records two core performance indicators for each strategy: win-rate (the percentage of profitable trades) and profit-factor (the ratio of gross profit to gross loss). In practice these metrics are inversely coupled: a higher win-rate often stems from tighter entry/exit thresholds that capture many small gains, while profit-factor rises when the strategy tolerates fewer, larger winners and cuts losses aggressively.

When evaluating a paper run, plot win-rate on the X-axis and profit-factor on the Y-axis. Points clustering near the upper-right corner indicate a balanced approach where the algorithm both wins frequently and extracts substantial profit per win. Points toward the lower-right show high profit-factor but low win-rate, typical of trend-following models that endure many losing trades but recover with occasional large moves. Conversely, points in the upper-left reflect high win-rate but low profit-factor, often seen in mean-reversion tactics that generate many modest gains offset by frequent small losses.

The optimal trade-off depends on risk appetite and capital constraints. For paper-only risk budgets, aim for a profit-factor above 1.5 while keeping win-rate above 45% to ensure sufficient trade frequency for statistical confidence without over-exposing to tail risk. Adjusting stop-loss levels, position sizing, and ATR-based filters shifts the curve, allowing developers to tune the strategy toward the desired region before any testnet deployment.
