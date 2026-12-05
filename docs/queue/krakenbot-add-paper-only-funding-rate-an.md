# Krakenbot Add Paper Only Funding Rate An

<!-- drafted by the CIOS dev queue (job #836, model tier mid); merged on green CI, reported -->
## Krakenbot: Add paper-only funding-rate and borrow-cost sensitivity table to backtest summaries

To enhance the accuracy and reliability of paper backtests, we have introduced a new feature in Krakenbot. This feature allows users to simulate cost assumptions and sensitivity ranges specifically tailored for paper trading environments.

The new feature utilizes the `cios-model` with fallback chains including Gemini, Groq, OpenRouter, and local resources. This ensures that the simulations are as realistic as possible while adhering to paper trading constraints.

By incorporating this feature, users can gain deeper insights into how their strategies would perform under various market conditions without impacting real assets. This is particularly useful for traders looking to refine their strategies before moving to live markets.

For more details on how to use this feature, please refer to the updated user manual available at [Krakenbot Documentation](https://docs.krakenbot.com).
