# Paper Kraken Document Risk Management Pa

<!-- drafted by the CIOS dev queue (job #765, model tier mid); merged on green CI, reported -->
## Paper Kraken: Document Risk Management Parameters for Paper Dashboard

In the `paper_dashboard.json` configuration file, risk management parameters are crucial for ensuring the safety and stability of your paper trading environment. These parameters help in controlling various aspects of trading operations, such as order execution, position sizing, and risk tolerance.

### Key Risk Parameters

- **Order Execution Strategy**: Determines how orders are placed. Options include:
  - `cios-model`: Uses advanced AI models for optimal order placement.
  - `fallback-chain-gemini`: Falls back to Gemini if primary model fails.
  - `groq`: Utilizes Groq's high-performance computing capabilities.
  - `openrouter`: Uses OpenRouter for decentralized order routing.
  - `local`: Executes orders locally without external dependencies.

- **Position Sizing**: Controls the amount of capital allocated per trade. Default is set at 10% of available funds.

- **Risk Tolerance**: Defines the maximum percentage of portfolio value that can be lost in a single trade. Default is 2%.

- **Stop Loss Percentage**: Sets the threshold below which a trade is automatically closed to limit losses. Default is 5%.

- **Take Profit Percentage**: Specifies the target profit level at which a trade is closed. Default is 10%.

These parameters are essential for managing risks associated with paper trading. Adjusting them according to your trading strategy and market conditions helps in maintaining control and minimizing potential losses. For more detailed information, refer to the official CIOS documentation.
