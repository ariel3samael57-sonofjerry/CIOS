# Century Sleeve 12 1 Tsmom Harness Calibr

<!-- drafted by the CIOS dev queue (job #10012, model tier large); merged on green CI, reported -->
## Design

The century sleeve 12-1 TSMOM harness integrates time series momentum logic with calibration routines drawn from published century evidence. It processes historical price series through fixed-point fitness evaluation and multi-objective scoring to measure profit factor against maximum drawdown. The design routes inputs via the evolve fitness module and paper backtest paths already present in the kernel sources. Calibration compares generated signals against documented century benchmarks using walk forward stability checks and regime detection. All steps remain within freestanding C11 constraints and avoid any live execution paths. The harness records outcomes through the journal and claim interfaces to support later verification. Acceptance requires that tests fail without the harness change and that host gate plus CI checks pass on the resulting unified diff. This approach keeps the implementation additive and limited to existing kernel structures such as monte carlo robustness and partial fill models.
