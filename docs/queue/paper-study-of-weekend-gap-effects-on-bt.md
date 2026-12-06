# Paper Study Of Weekend Gap Effects On Bt

<!-- drafted by the CIOS dev queue (job #2610, model tier large); merged on green CI, reported -->
## Paper study of weekend gap effects on BTC volatility clustering

This study examines weekend gap effects on BTC volatility clustering using only archived testnet-style data sets. The analysis runs under cios-model with the specified fallback chain of gemini, groq, openrouter, and local execution. All processing stays within paper or testnet boundaries and excludes any mainnet activity, live orders, or external keys.

The workflow begins with data ingestion from preserved testnet archives. Gap detection identifies price discontinuities between Friday close and Monday open. Volatility clustering metrics apply standard statistical measures to quantify persistence after each gap. Results feed into a controlled backtest harness that records outcomes without altering source files.

CIOS kernel components such as paper_backtest.c and paper_fitness.c supply the execution environment. Output remains limited to summary statistics and annotated logs. The document records only reproducible steps that fit within existing scheduler constraints and t3.micro load limits. All observations stay factual and confined to the archived data scope.
