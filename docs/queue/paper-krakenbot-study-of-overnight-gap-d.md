# Paper Krakenbot Study Of Overnight Gap D

<!-- drafted by the CIOS dev queue (job #16155, model tier large); merged on green CI, reported -->
## Paper krakenbot: Study of overnight gap distribution on BTC/USDT paper data

This section records a paper-only historical analysis of overnight gap distributions for BTC/USDT using replayed market data. All work stays within test vectors and kernel modules that operate on static datasets. No live orders, wallets, or external accounts are involved at any stage.

The study draws on paper_overnight_gap_risk and paper_kraken modules to measure gap frequency, size, and correlation with session filters. Input consists of recorded close and next-open pairs processed through walkforward and regime routines. Metrics include gap magnitude histograms and conditional expected shortfall computed via fixed-point arithmetic inside the kernel.

cios-model runs the analysis with the ordered fallback chain of gemini, groq, openrouter, and local execution. Each pass produces deterministic output files stored under the drive. Results feed into fitness and risk_budget calculations that remain entirely offline.

Host gate checks confirm that the generated reports match expected test vectors. CI remains green only when the full chain completes without deviation from recorded baselines. The approach isolates gap statistics for later use in paper position sizing and trailing logic while preserving strict separation from any production path.
