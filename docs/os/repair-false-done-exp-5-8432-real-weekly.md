# Repair False Done Exp 5 8432 Real Weekly

<!-- drafted by the CIOS dev queue (job #8710, model tier large); merged on green CI, reported -->
## Design
The repair for EXP-5 issue 8432 replaces false completion flags with a weekly scorecard harness that runs against live kernel fitness paths. The harness pulls base fitness, turnover, and regime data from paper evolve modules then forces explicit zero entries for any week that records no trades. This prevents silent omission of empty periods and produces an honest aggregate score. Integration occurs through existing evolve and paper fitness entry points without altering core scheduler or memory paths. Validation requires that tests fail on the prior stub logic and pass only after the harness change is applied. All steps stay within the documented CI gate sequence so that merge occurs only on green status. The approach keeps output minimal while ensuring zero-trade honesty is visible in every scorecard run.
