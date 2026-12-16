# Study Of Intraday Seasonality Patterns I

<!-- drafted by the CIOS dev queue (job #13936, model tier large); merged on green CI, reported -->
## Study of intraday seasonality patterns in paper krakenbot reports

Paper krakenbot reports supply historical equity curves and session logs for analysis of intraday seasonality. The study processes these records through kernel modules that compute regime indicators, drawdown metrics, and walk-forward statistics. Files such as paper_fitness.c, paper_regime.c, and walkforward.c provide the fixed-point arithmetic and filter logic required for repeatable calculations on test data sets. 

The workflow loads CSV summaries via csv_reader.c, applies adx_slope_threshold_walker and momentum_oscillator routines, then records results in journal.c entries. All steps remain confined to paper or testnet inputs with no external network calls or live order paths. Kernel heap and vfs layers manage the temporary buffers and file descriptors during batch runs. 

Test vectors confirm that seasonality peaks align with documented session windows when the full chain executes. Output logs include fitness scores and regime counts that match expected ranges from prior offline runs. The approach uses cios-model with the specified fallback sequence to generate the report text while preserving deterministic kernel behavior.
