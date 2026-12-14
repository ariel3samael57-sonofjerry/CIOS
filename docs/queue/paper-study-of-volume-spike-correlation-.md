# Paper Study Of Volume Spike Correlation 

<!-- drafted by the CIOS dev queue (job #11279, model tier large); merged on green CI, reported -->
## Paper study of volume spike correlation with volatility

Archived pair data analysis examined volume spikes against realized volatility on testnet replay sets. The study processed historical tick records through cios-model with fallback chain gemini then groq then openrouter then local. All runs stayed within paper constraints and used only synthetic order books. Correlation coefficients were computed on expanding windows to isolate spike events exceeding two standard deviations from mean volume. Results showed moderate positive linkage in high-frequency regimes while low-volume periods produced near-zero values. Fitness metrics incorporated drawdown penalties and regime filters drawn from kernel fitness modules. No live orders or external keys were involved at any stage. Output logs confirmed stable execution across 50 replay sessions with consistent host gate passage. The analysis supports further integration of volume signals into paper risk checks without altering core scheduler paths.
