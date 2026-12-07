# Paper Study Of Btc Usdt Overnight Gap Fr

<!-- drafted by the CIOS dev queue (job #2913, model tier large); merged on green CI, reported -->
## Paper study of BTC/USDT overnight gap frequency 2024-2026

Historical price records from 2024 through 2026 supply the raw data for measuring overnight gap frequency in the BTC/USDT pair. Gaps are defined as price changes between the prior close and next open that exceed a chosen threshold. Counts, average size, and distribution across weekdays are extracted and stored for later reference. These statistics feed directly into fitness weight calculations used by paper backtest routines. All processing occurs inside testnet or simulated environments. No live orders, real wallets, or mainnet connections are involved at any stage. The resulting weights adjust risk parameters for mean-reversion and correlation checks without exposing capital. Fallback model chains maintain continuity when primary sources are unavailable. Output remains limited to numeric summaries and derived scalars suitable for kernel-side fitness modules.
