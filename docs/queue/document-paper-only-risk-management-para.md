# Document Paper Only Risk Management Para

<!-- drafted by the CIOS dev queue (job #896, model tier mid); merged on green CI, reported -->
## Document paper-only risk management parameters

For paper trading experiments using the cios-model with fallback chains Gemini, Groq, OpenRouter, and Local, the following standard risk limits are established:

- **Position Size**: Maximum position size per trade is set at $1,000 USD.
- **Stop Loss**: A stop loss order is placed at 1% below the entry price for long positions and 1% above the entry price for short positions.
- **Take Profit**: A take profit order is set at 2% above the entry price for long positions and 2% below the entry price for short positions.
- **Maximum Active Trades**: No more than three active trades can be held simultaneously across all available fallback chains.
- **Daily Trading Limit**: A maximum of five trades per day is allowed to prevent excessive market impact.

These parameters ensure that paper trading experiments remain within controlled risk levels, allowing developers to safely test strategies without impacting real markets or risking personal funds.
