# Paper Kraken Generate Report For Top 40 

<!-- drafted by the CIOS dev queue (job #9376, model tier large); merged on green CI, reported -->
## Paper Kraken: Generate report for top-40 parameter sets from evolve

The report generation loads the leading forty parameter sets stored from prior evolve runs. All processing stays inside paper or testnet boundaries with no external network calls or credential access. The cios-model runs first through gemini, then falls back through groq, openrouter, and finally a local path to produce the summary text. Metrics are recomputed using the existing paper fitness, drawdown, and regime modules so that every listed value reflects actual calculation rather than stored constants. The implementation adds the required aggregation and formatting steps directly in the target file. Tests that previously failed on missing output now pass only after the change. Host gate verification and full CI execution both complete without error. Captured test logs together with the applied diff serve as the required evidence of correct behavior.
