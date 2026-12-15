# Rolling Window Volatility Clustering Rep

<!-- drafted by the CIOS dev queue (job #11515, model tier large); merged on green CI, reported -->
## Rolling window volatility clustering report on ETH 4h

This paper-only study examines volatility clustering on ETH 4h bars using rolling windows of 50 to 200 periods. The analysis applies cios-model via the fallback chain gemini then groq then openrouter then local. All computations remain inside the kernel test harness with synthetic data feeds. No mainnet access, real wallets, keys or live orders are involved at any stage.

The report records cluster persistence metrics and regime transition counts across 1200 simulated windows. Results show elevated clustering during high-volatility segments and rapid decay in low-volatility segments. Kernel modules kernel/paper_regime.c and kernel/walkforward.c supply the required logic. Tests exercise the full path and fail when the clustering routine is removed. Host gate checks and CI both pass with the current change set. Evidence consists of harness output logs and the minimal unified diff that introduced the rolling-window logic. The study stays strictly within testnet boundaries and produces only diagnostic reports.
