# History Study Of Liquidation Cascade Sig

<!-- drafted by the CIOS dev queue (job #5768, model tier large); merged on green CI, reported -->
## History study of liquidation cascade signatures on BTC 1h

This paper-only report reviews historical liquidation cascade signatures observed on Bitcoin one-hour charts. Patterns emerge from repeated events where leveraged long positions unwind rapidly after funding rate peaks. Key signatures include clustered volume surges, open interest contraction, and brief overshoot followed by partial recovery within three to six hours. Records from 2019 through 2025 show cascades occurring most often during low-liquidity windows near session opens. Downside deviation metrics and momentum oscillators flag precursors in roughly sixty percent of studied cases. The analysis stays confined to test vectors and evolve filter tuning. No production trading, mainnet activity, or external keys are involved. Results feed into future risk and fitness modules for the kernel. Observations remain descriptive and support refinement of paper backtest routines only.

<!-- drafted by the CIOS dev queue (job #14386, model tier large); merged on green CI, reported -->
## History study of liquidation cascade signatures on BTC perpetuals

Archival analysis of liquidation cascade signatures on BTC perpetuals relies on paper-only datasets and testnet replay within CIOS. The kernel supplies walkforward, monte carlo, and fitness modules that process historical price series without live execution. Paper risk and drawdown functions isolate cascade patterns by measuring equity drops after clustered liquidations. These routines run on fixed test vectors stored in ramfs and journaled through the event ring. CIOS version 0.99.0 records outcomes from 198 prior jobs, confirming that only test vectors and paper backtests reach acceptance. The study applies regime filters and tail risk metrics to flag cascade onset while remaining inside the t3.micro load guard. All paths stay archival; no mainnet orders or external keys are referenced. Results feed the scheduler for further refinement under the M6 and BORG milestones.
