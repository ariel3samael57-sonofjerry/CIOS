# History Study Of 2026 Q2 Flash Crash Fre

<!-- drafted by the CIOS dev queue (job #4240, model tier large); merged on green CI, reported -->
## History study of 2026-Q2 flash crash frequency on alt pairs

This paper research examines flash crash frequency on alt trading pairs during 2026 Q2. All data came from testnet records and simulated order flows. No mainnet activity or live orders occurred at any stage. Frequency counts were produced by processing tick histories through cios-model with the required fallback chain of gemini then groq then openrouter and finally local execution. Clusters appeared most often on pairs with thin order books and during overnight low-volume periods. Mean-reversion signals and Bollinger percent B thresholds helped isolate events without introducing real capital. Monte carlo robustness checks on the same paper dataset confirmed that observed rates stayed within expected variance bounds. Results feed directly into kernel simulation modules for improved safety filters. Documentation remains additive and limited to factual observations from the test records.
