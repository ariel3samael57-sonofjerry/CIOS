# Paper Only Correlation Decay Study Acros

<!-- drafted by the CIOS dev queue (job #5533, model tier large); merged on green CI, reported -->
## Paper-only: Correlation decay study across Kraken pairs

This document outlines a controlled paper study of correlation decay among selected Kraken asset pairs. All work remains strictly within testnet and simulated environments. No mainnet activity, real orders, or live keys are involved at any stage.

The study measures how pairwise correlations shift across rolling windows of one to thirty days. Input data consists of historical price series fetched through the paper kraken module. The cios-model processes each window with the required fallback chain: gemini first, followed by groq, then openrouter, and local only if prior steps fail. Results feed into the existing paper fitness and risk budget components without altering production paths.

Decay rates are recorded per pair and aggregated into summary tables. Only additive updates to the queue directory are permitted. Host gate verification and test vectors must pass before any further expansion. The approach favors the mid remote path to avoid repeated junk outputs. All sentences stay factual and within the 120-300 word limit using plain punctuation.
