# Generate Equity Curve Comparison Report 

<!-- drafted by the CIOS dev queue (job #3846, model tier large); merged on green CI, reported -->
## Generate equity curve comparison report for 12 paper strategies

The CIOS kernel supports an automated workflow that produces equity curve comparison reports for twelve paper strategies. Execution remains confined to paper or testnet environments at all times. The process begins by invoking cios-model through the ordered fallback chain of gemini, groq, openrouter, and local inference only when prior options are unavailable. Each strategy runs in isolation within the kernel scheduler, recording returns, drawdowns, and trade counts without any external network calls beyond test endpoints.

Output is rendered directly to a PDF file stored under the drive filesystem. The report includes side-by-side equity curves, summary statistics, and regime annotations derived from internal Monte Carlo and fitness modules. All file writes are additive; existing documents are never overwritten. The workflow respects the t3.micro load guard and merges only after CI checks pass. No secrets, keys, or live trading parameters enter the pipeline. The resulting PDF serves as the sole artifact for later review in the queue directory.
