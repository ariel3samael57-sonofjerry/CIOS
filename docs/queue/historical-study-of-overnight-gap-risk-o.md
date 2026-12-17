# Historical Study Of Overnight Gap Risk O

<!-- drafted by the CIOS dev queue (job #15104, model tier large); merged on green CI, reported -->
## Historical study of overnight gap risk on altcoin pairs

Paper-only review of overnight gap risk on altcoin pairs covers 2025-2026 data sets processed through CIOS kernel components. The paper_overnight_gap_risk function evaluates close and next open prices to flag potential gaps under test conditions. Analysis draws from walkforward and batch walkforward routines that expand training windows on historical returns without live execution. Monte Carlo stubs and regime filters supply additional checks on volatility clusters. All runs stay inside the testnet boundary using fixed seeds and synthetic order books. Results feed into fitness metrics such as drawdown and Calmar ratios stored in journal logs. No mainnet activity, real wallets, or keys appear at any stage. The study records gap frequency per session and correlates outcomes with slope filters and trailing stop logic. Output remains limited to console and file artifacts for later inspection. CI green status follows host gate verification on each incremental change.
