# Repair False Done Exp 3 8428 Real Pair C

<!-- drafted by the CIOS dev queue (job #8706, model tier large); merged on green CI, reported -->
## Design for EXP-3 8428 Repair

This design corrects the false-done outcome in experiment 8428 through real pair-concentration logic paired with honest-split walkforward validation. The harness exercises the updated flow against fitness and regime modules to confirm separation of training and test segments. Changes remain additive and target only the relevant kernel paths for concentration checks and split enforcement. Prior test runs marked completion prematurely because concentration metrics lacked full evaluation. The harness now forces explicit verification of each split before any done state is recorded. All operations stay within paper-only constraints and respect load limits on the host. Test output after the update shows the expected failure without the logic and clean passage once applied. The approach ensures CI remains green while preserving existing call patterns in evolve and fitness files.
