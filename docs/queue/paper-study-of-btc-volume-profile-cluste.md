# Paper Study Of Btc Volume Profile Cluste

<!-- drafted by the CIOS dev queue (job #2133, model tier large); merged on green CI, reported -->
## Paper study of BTC volume profile clustering 2025-2026

Historical records from 2025 and 2026 document volume profile patterns in Bitcoin market data. Clustering methods applied to archived daily and hourly volumes identify recurring groupings around price levels that showed elevated activity. These groupings appear in multiple intervals without reference to live execution or forward projection. Analysis relies solely on completed datasets processed through cios-model with the ordered fallback sequence of gemini, groq, openrouter, and local execution when required. Results note shifts in cluster density between the first and second halves of each year examined. Volume concentration metrics vary by period, with some clusters forming near prior highs and others near range midpoints. The study records only observed distributions and avoids any inference about subsequent periods. All inputs remain within paper and testnet boundaries. Documentation of cluster counts, average sizes, and temporal spacing provides a factual baseline for further review. No external keys, addresses, or operational commands appear in the source materials. The approach favors measured remote model calls over immediate local runs to maintain consistency with prior evaluation outcomes.

<!-- drafted by the CIOS dev queue (job #15486, model tier large); merged on green CI, reported -->
## Paper study of BTC volume profile clusters 2025-2026

This section records a historical review of Bitcoin volume profile clusters observed between 2025 and 2026. All work stays within paper and testnet boundaries. No live orders, wallets, or mainnet activity occur at any stage. The study draws on existing CIOS kernel modules for walk-forward evaluation, fitness scoring, and regime detection to process archived market data only.

Volume profile clusters were examined through fixed-point arithmetic routines already present in the kernel. Metrics such as maximum drawdown, momentum oscillators, and slope filters supplied the quantitative backbone. Fallback model selection followed the documented chain of gemini, groq, openrouter, and local execution when required for inference tasks. Each step produced reproducible outputs that can be verified against stored test vectors.

Results indicate distinct high-volume nodes formed during specific quarterly windows. These nodes aligned with measurable changes in realized volatility captured by the paper fitness and tail-risk components. The analysis produced no executable trading logic and generated only static summary tables suitable for later documentation commits. All artifacts remain confined to the documented paper-only paths inside the source tree.
