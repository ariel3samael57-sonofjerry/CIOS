# Phase Next Scheduler Service Evolve Lockstep Cutover Muse Enables Cios Evolve Ti

<!-- drafted by the CIOS dev queue (job #528, model tier mid); merged on green CI, reported -->
## Phase next: Scheduler service - Evolve lockstep cutover

The scheduler service must transition from cron-based polling to a timer-based lockstep mechanism. This change ensures that the evolve process and the watchdog extension occur atomically, preventing race conditions during the cutover. The primary goal is to enable the cios-evolve.timer unit while simultaneously removing the legacy 02:15 cron entry. This synchronization is critical to avoid duplicate executions or missed cycles during the migration period.

The implementation plan focuses on a two-stage verification process. First, the new timer unit is defined with a precise interval that matches the previous cron schedule. The watchdog logic is extended to monitor the timer state, ensuring that if the timer fails to fire, the system triggers a safe fallback to the legacy cron path. This fallback mechanism remains active until the timer has successfully completed three consecutive cycles.

Testing will be conducted in a paper-trading environment only. No real wallets or live orders will be involved. The test suite will verify that the timer unit loads correctly and that the cron entry is removed without leaving orphaned processes. The watchdog extension will be validated by simulating timer failures and confirming that the fallback mechanism activates as expected.

The patch will be a unified diff that modifies the scheduler configuration files. It will include the new timer unit definition and the removal of the cron line. The diff must apply cleanly with git apply. No new ports or instance-type changes are permitted. The work must remain within the existing disk and memory budgets. The final step is to verify that the scheduler service reports a healthy status after the cutover. This ensures that the evolve process continues uninterrupted. The documentation will be updated to reflect the new timer-based scheduling model. All changes will be reviewed for compliance with the CIOS development practices. The merge will only occur after CI is green and all tests pass. This approach minimizes risk and ensures a smooth transition to the new scheduling mechanism.
