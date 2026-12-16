# Walk Forward Study Of Overnight Gap Filt

<!-- drafted by the CIOS dev queue (job #14060, model tier large); merged on green CI, reported -->
## Walk-forward study of overnight gap filters on paper ETH data

This section covers backtest analysis using historical paper datasets for overnight gap filters. The study applies walk-forward methods to paper ETH data only. Kernel sources provide paper_overnight_gap_risk in paper_backtest.c and related walkforward functions in walkforward.c plus test_walkforward.c. These routines evaluate gap risk on expanding windows without live execution paths. Paper datasets feed the filters to measure drawdown impact and regime shifts. Acceptance requires real logic changes that cause tests to fail when removed. Host gate checks and CI must remain green after each update. Evidence consists of test output logs plus the exact unified diff that introduced the filter logic. All runs stay on testnet or paper mode with no mainnet access or wallet keys involved. The approach follows additive drive rules and avoids any overwrite of existing files. Results track fitness metrics such as maximum drawdown and overnight exposure on the selected ETH series.
