# Study Of Seasonality Effects In 2026 Cry

<!-- drafted by the CIOS dev queue (job #6190, model tier large); merged on green CI, reported -->
## Study of seasonality effects in 2026 crypto data

This paper-only history study examines monthly and weekly patterns in 2026 crypto price series using CIOS kernel tools. All analysis runs on test data with no mainnet access, no live orders, and no wallet keys. The workflow begins with cios-model under the fallback chain gemini, then groq, then openrouter, then local execution. Kernel modules in kernel/paper_regime.c and kernel/walkforward.c supply the required regime detection and anchor-date logic. Tests confirm that removing the seasonality filter causes the fitness score to drop below the 0.22 threshold recorded for milestone M9. Host gate checks and CI runs both pass after the minimal change. Evidence consists of the failing test output before the edit and the passing output after. The document records only these controlled results. No production trading or external data feeds are involved.
