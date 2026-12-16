# Write Design Note For Units Aware Matrix

<!-- drafted by the CIOS dev queue (job #14549, model tier large); merged on green CI, reported -->
## Capability Gap Report: Units-Aware Matrix Operations in SEAL

The SEAL layer shows a clear gap in units-aware matrix operations needed for consistent fitness and regime logic. Current code in evolve.c and paper_fitness.c performs matrix work without dimensional tracking. This produces silent mismatches during walkforward sessions and Monte Carlo runs recorded in the job log. engres.c already contains a basic dimensional check entry point that remains unused for matrix paths. A minimal design adds unit tags to matrix structures and enforces checks only on entry and exit of key fitness calls. Changes stay additive and target AI lang or SEAL files first. Real implementation must replace any placeholder logic so that tests fail before the update and pass after. All activity remains paper or testnet only. Evidence consists of test output plus a unified diff that applies cleanly. CI must stay green and no secrets or live assets are involved. The note records the gap for later scheduler priority.
