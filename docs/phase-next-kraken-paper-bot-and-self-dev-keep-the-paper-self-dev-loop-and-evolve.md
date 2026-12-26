# Phase Next Kraken Paper Bot And Self Dev Keep The Paper Self Dev Loop And Evolve

<!-- drafted by the CIOS dev queue (job #534, model tier mid); merged on green CI, reported -->
## Phase next: Kraken paper bot and self-dev

Maintain the continuous paper trading loop for the Kraken workstream. The system must execute exactly twenty KRAKEN jobs per night, feeding one job into the self-dev pipeline each cycle. This steady cadence ensures the evolve process receives consistent, low-volume data without overwhelming the t3.micro load guard. No mainnet trading, live orders, or real wallet interactions are permitted. All activity remains strictly within the paper trading environment.

Strategy promotion is gated by strict out-of-sample and validation checks. A strategy is only promoted when it passes both OOS and validation gates. If either gate fails, the strategy remains in the paper loop for further iteration. This prevents premature deployment of underperforming or overfitted models. The self-dev loop continues running regardless of promotion status, ensuring constant evolution and testing.

Operational constraints are absolute. No new ports may be opened, and no instance type changes are allowed. The system must stay within the existing infrastructure budget. Secrets and keys must never be committed or exposed. All documentation and code changes must follow the unified diff format for safe application. If a backend times out, the system fails over to the next remote in the chain rather than extending a single call. This ensures reliability without violating the configured time caps.

The plan prioritizes stability and safety over speed. By keeping the paper loop active and enforcing strict promotion gates, the system minimizes risk while allowing continuous improvement. The twenty nightly jobs provide a controlled environment for testing new ideas. This approach aligns with the CIOS development practices, focusing on incremental, verifiable progress. The goal is to build a robust, self-improving trading system that operates safely within its defined boundaries.
