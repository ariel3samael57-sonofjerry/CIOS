# Paper Kraken Generate Historical Slippag

<!-- drafted by the CIOS dev queue (job #792, model tier mid); merged on green CI, reported -->
## Paper Kraken: Generate Historical Slippage Impact Report

To analyze historical order book depth and estimate realistic slippage for paper backtests using CIOS, follow these steps:

1. **Set Up Environment**: Ensure your development environment is set up with CIOS and the necessary dependencies.

2. **Configure Sources**: In `cios-model`, configure the fallback sources as follows:
   - Gemini
   - Groq
   - OpenRouter
   - Local

3. **Run Backtest**:
   - Execute the backtest script located at `scripts/backtest-paper.sh`.
   - This script will use the configured sources to fetch historical order book data.

4. **Generate Report**:
   - After the backtest completes, run the report generation script at `scripts/generate-report.sh`.
   - This script will output the historical slippage impact report in a readable format.

5. **Review Results**: Review the generated report to understand the potential slippage during historical trades.

By following these steps, you can effectively generate a historical slippage impact report for paper backtests using CIOS, ensuring accurate simulation of market conditions.
