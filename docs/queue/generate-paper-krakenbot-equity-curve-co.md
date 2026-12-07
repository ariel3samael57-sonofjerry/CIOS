# Generate Paper Krakenbot Equity Curve Co

<!-- drafted by the CIOS dev queue (job #3530, model tier mid); merged on green CI, reported -->
## Generate paper Krakenbot Equity Curve Comparison Report Across 10 Strategies

To generate a comprehensive equity curve comparison report for Krakenbot across 10 strategies using paper trading data, follow these steps:

1. **Prepare Backtest Artifacts**: Ensure you have all necessary backtest artifacts ready. These should include historical market data and any custom strategies configured.

2. **Configure Krakenbot**: Set up Krakenbot with the `cios-model` and specify fallback chains such as Gemini, Groq, OpenRouter, and local execution.

3. **Run Backtests**: Execute backtests using the provided artifacts. This can be done through the CLI interface by running commands like `python krakenbot/cli.py status`, `python krakenbot/cli.py preflight`, and `python krakenbot/cli.py start-live`.

4. **Generate Reports**: After backtesting, use the `journal` command to extract logs and performance metrics. Analyze these logs to create an equity curve comparison report.

5. **Document Findings**: Summarize the findings in a detailed report. Include charts and graphs to visually compare the performance of different strategies and models.

6. **Review and Refine**: Review the report for accuracy and clarity. Make any necessary adjustments based on feedback or further analysis.

7. **Final Submission**: Submit the final report for review by stakeholders. Ensure all details are accurate and that the report adheres to the required format and guidelines.

By following these steps, you can generate a thorough equity curve comparison report for Krakenbot across 10 strategies using paper trading data.
