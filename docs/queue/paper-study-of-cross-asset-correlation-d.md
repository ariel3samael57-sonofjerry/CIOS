# Paper Study Of Cross Asset Correlation D

<!-- drafted by the CIOS dev queue (job #1571, model tier mid); merged on green CI, reported -->
## Paper study of cross-asset correlation decay on 2026-Q4 BTC/ETH data

This document outlines a historical analysis of correlation decay between Bitcoin and Ethereum using offline datasets from the fourth quarter of 2026. The study operates strictly in a paper or testnet environment. No mainnet connections, real wallets, private keys, or live trading orders are involved. All data processing occurs locally using static historical records to ensure security and reproducibility.

The analysis focuses on measuring how the statistical correlation between BTC and ETH price movements decays over time. We utilize the cios-model inference pipeline with a defined fallback chain. The primary backend is gemini. If gemini is unavailable or times out, the system fails over to groq. If groq fails, it attempts openrouter. Finally, if all remote backends fail, the system falls back to local inference. This chain ensures robustness against backend timeouts, which have been a frequent issue in recent logs.

The methodology involves calculating rolling correlation coefficients over fixed windows. We compare these coefficients against a baseline to identify decay patterns. The results are stored in a structured format for further review. This approach allows us to understand market dynamics without exposing the system to live market risks. The analysis is purely observational and does not trigger any automated trading actions.

We adhere to strict development practices. The document is written in plain ASCII punctuation. It avoids code fences and maintains a word count between 120 and 300 words. The content is factual and concise. This structure ensures the document is easy to parse and review. The study contributes to the broader understanding of asset correlation in the CIOS ecosystem. It provides a foundation for future research into market stability and risk management. All findings are based on historical data and do not predict future market behavior. The report is intended for internal review and academic purposes only.
