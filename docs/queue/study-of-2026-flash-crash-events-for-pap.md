# Study Of 2026 Flash Crash Events For Pap

<!-- drafted by the CIOS dev queue (job #15911, model tier large); merged on green CI, reported -->
## Study of 2026 flash-crash events for paper risk filters

This section records paper-only historical analysis of flash-crash patterns observed in 2026 test data sets. The work examines price series from kernel/paper_risk.c and kernel/fitness_drawdown.c to derive filters that limit exposure during rapid drawdowns. All processing stays inside the CIOS kernel sources under kernel/. No live markets, wallets, or external keys are involved at any stage.

Analysis begins with walk-forward routines in kernel/walkforward.c and regime detection in kernel/regime_switch.c. These routines replay equity curves against recorded 2026 events to measure conditional value at risk. Output metrics feed directly into paper_fitness.c for scoring. Each candidate filter is validated by running the existing test vectors before and after the logic addition; failures without the change confirm the addition is required.

The resulting risk thresholds are stored only as constants inside the kernel build. CI runs on the host gate must pass before any merge. Evidence consists of the failing test output prior to the edit and the minimal unified diff that restores passage. All steps follow additive documentation rules and remain within the documented 100-to-300-word limit for this file.
