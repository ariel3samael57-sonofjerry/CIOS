# Paper Kraken Study Of Session Based Vola

<!-- drafted by the CIOS dev queue (job #9104, model tier large); merged on green CI, reported -->
## Paper Kraken: Study of session-based volatility on 2026-Q4 data

This paper-only historical research slice examines session-based volatility patterns drawn from 2026-Q4 data using CIOS kernel components. The work relies exclusively on testnet and paper artifacts in kernel/paper_kraken.c, kernel/paper_kraken_backtest.c, kernel/paper_regime.c, kernel/walkforward.c and related fitness modules. All analysis stays within freestanding C11 routines that compute regime thresholds, walk-forward stability and partial profit scaling without any live execution paths.

The study applies filter_session_hourly and paper_regime_adx_threshold to segment hourly returns, then measures stability across expanding windows via walk_forward_stability. Fixed-point fitness calculations from evolve.c and paper_fitness.c weight profit against drawdown under controlled volatility regimes. No mainnet access, real wallets or external keys are involved at any stage.

Results feed into queue_monitor and claim logic for scheduler scoring. Acceptance requires passing host gate checks and CI runs that demonstrate measurable change in the target logic. Evidence consists of test output logs plus the minimal unified diff that alters only the required session filter and regime gate. The approach follows additive drive rules and avoids any scaffolding or comment-only edits.
