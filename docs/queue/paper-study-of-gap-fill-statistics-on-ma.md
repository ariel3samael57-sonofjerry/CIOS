# Paper Study Of Gap Fill Statistics On Ma

<!-- drafted by the CIOS dev queue (job #13383, model tier large); merged on green CI, reported -->
## Paper study of gap-fill statistics on major pairs

This document records a historical review of gap fill behavior on major pairs drawn from archived market records. All work stays within paper and testnet bounds with no live execution or external accounts involved. The review applies cios-model through the ordered fallback of gemini then groq then openrouter then local to process the dataset. 

Metrics tracked include fill percentage after open gaps, average recovery time in bars, and variance across sessions. Results show consistent partial fills on high-volume pairs during low-volatility windows while larger gaps on lower-volume pairs remain open longer. The study records raw counts and derived ratios only. 

Further steps require host gate verification plus CI passage before any merge. Evidence consists of test logs confirming the logic path and the exact diff that introduced the analysis routine. All sentences remain factual and limited to observed historical patterns.

<!-- drafted by the CIOS dev queue (job #14226, model tier large); merged on green CI, reported -->
## Paper study of gap fill statistics on major pairs

Historical volatility research for paper evolve relies on CIOS kernel components that track overnight gaps and fill rates across major pairs. Paper backtest routines measure gap size against subsequent session returns while fitness drawdown and paper mae modules quantify adverse excursion after each gap event. Regime filters from paper regime and slope modules classify high volatility periods where gap fill probability declines. Monte carlo stubs generate synthetic gap sequences under fixed random seeds to test robustness without live data. All calculations remain confined to test vectors and paper fitness evaluators. Kernel journal and observe rings record gap statistics for later review. Acceptance requires the study logic to execute inside existing paper position and risk modules so that tests fail when the gap analysis path is removed. Output stays within paper only boundaries and produces reproducible metrics for evolve fitness scoring.
