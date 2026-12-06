# Paper Study Of Liquidation Cascade Patte

<!-- drafted by the CIOS dev queue (job #2406, model tier tiny); merged on green CI, reported -->
## Paper study of liquidation cascade patterns on BTC 2025-2026

This section outlines a controlled review of public historical data on BTC liquidation cascades from 2025 through 2026. Analysis stays limited to archived exchange records and testnet simulations. No live trading, mainnet access, or private keys are involved at any stage.

The study begins with cios-model as primary inference path. On any failure the chain falls back first to gemini, then groq, then openrouter, and finally a local instance. Each step records token usage and latency to maintain efficiency.

Data sources include only publicly released order-book snapshots and reported liquidation volumes. Metrics track cascade depth, recovery time, and correlation with external news events. Results feed into kernel-level logging routines already present in journal.c and learn.c for later offline review.

All processing occurs inside the CIOS freestanding environment. Output files remain additive and are written only to designated queue locations. The workflow enforces green CI checks before any merge. Total length of the resulting report is kept between 120 and 300 words to satisfy documentation standards.
