# Paper Kraken Define Fitness Function For

<!-- drafted by the CIOS dev queue (job #653, model tier mid); merged on green CI, reported -->
## Paper Kraken: Define Fitness Function for Strategy Evolution

In the paper-evolve loop of CIOS, the fitness function is crucial for evaluating the performance of trading strategies. This function assesses how well a strategy performs against predefined metrics, such as profitability, risk management, and consistency.

The fitness function uses a multi-criteria approach, combining data from multiple sources to provide a comprehensive evaluation. It starts by utilizing the `cios-model` for initial analysis. If `cios-model` is unavailable, it falls back to using `gemini`, followed by `groq`, and finally `openrouter`. For local testing, a mock environment is used.

The primary metrics considered include:
- **Profitability**: Total gains or losses over a specified period.
- **Risk Management**: Ability to control and mitigate risks through stop-loss orders and position sizing.
- **Consistency**: Reliability of the strategy across different market conditions.

The fitness score is calculated as a weighted sum of these metrics, with weights determined based on their importance to the overall strategy evaluation. A higher fitness score indicates a more effective strategy.

This iterative process allows for continuous improvement of trading strategies, ensuring they remain competitive in the dynamic market environment.
