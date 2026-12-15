# Historical Study Of Weekend Gap Clusteri

<!-- drafted by the CIOS dev queue (job #11655, model tier large); merged on green CI, reported -->
## Historical study of weekend gap clustering on BTC

Analysis of weekend gap clustering on BTC uses only 2026 paper data processed inside CIOS. Kernel routines from paper backtest and fitness modules compute gap statistics and regime filters without any live orders. Ingestion flows through colab ingest then regime and walkforward components to isolate clusters by session. Monte carlo and fitness drawdown helpers quantify robustness across expanding windows while the scheduler records outcomes. All activity stays inside testnet bounds with additive drive updates only. Four successes from one hundred ninety eight logged jobs guide selection of stable paths. Model fallback order runs cios-model first then gemini groq openrouter and local last. Host gate checks plus CI green status precede any merge. Test output and the exact unified diff supply evidence that real logic executes only after the change. This keeps every token and every cycle accountable to the acceptance criteria.
