# Generate Paper Backtest Equity Curve Com

<!-- drafted by the CIOS dev queue (job #1860, model tier mid); merged on green CI, reported -->
## Generate paper backtest equity curve comparison report

To generate a paper backtest equity curve comparison report using the CIOS operating system kernel, follow these steps:

1. **Set up your environment**: Ensure you have the necessary dependencies installed and configured for running backtests.

2. **Configure the backtest parameters**:
   - Set the `strategy_variant` parameter to compare different strategies.
   - Choose `paper` as the execution mode to avoid any real-world impacts.

3. **Select the model and fallback chains**:
   - Use `cios-model` as the primary model.
   - Fallback to `gemini`, `groq`, `openrouter`, and finally `local`.

4. **Run the backtests**:
   - Execute the backtests for each strategy variant using the specified model and fallback chains.
   - Collect the results for each strategy.

5. **Generate the report**:
   - Compare the equity curves of all strategy variants.
   - Create a detailed report highlighting the performance differences.
   - Include charts and graphs for visual analysis.

6. **Review and finalize**:
   - Review the report for accuracy and clarity.
   - Make any necessary adjustments based on feedback or further analysis.

7. **Submit for approval**:
   - Submit the final report for review by stakeholders.
   - Ensure all sensitive information is redacted before submission.

By following these steps, you can generate a comprehensive paper backtest equity curve comparison report using the CIOS operating system kernel. This process ensures a fair and transparent evaluation of different strategies without any real-world implications.
