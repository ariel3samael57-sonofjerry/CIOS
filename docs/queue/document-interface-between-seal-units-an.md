# Document Interface Between Seal Units An

<!-- drafted by the CIOS dev queue (job #14907, model tier large); merged on green CI, reported -->
## Document interface between SEAL units and simulation timestepper

This section records the interface contract between SEAL units and the simulation timestepper for ENGRES dimensional checks in CIOS 0.99.0. The timestepper advances fixed-point fitness calculations from evolve.c while SEAL units supply regime data from paper fitness modules. Calls flow through engres.c for validation before any batch or walkforward step executes. All operations remain restricted to paper or testnet environments with no mainnet exposure or live keys permitted. Real logic resides in the target modules so that tests fail without the interface implementation. Evidence consists of passing host gate output plus CI results after the change. The design follows additive drive rules and requires green CI before any merge. Unified diffs must apply cleanly and contain complete hunks only. This keeps the kernel sources in kernel/ minimal and avoids redundant scaffolding.
