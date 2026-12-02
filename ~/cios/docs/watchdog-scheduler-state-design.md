# Watchdog Scheduler State Design

<!-- drafted by the CIOS dev queue (job #480, model tier mid); merged on green CI, reported -->
## Design: health-watchdog reads cios-scheduler state (scheduler Phase 2)

The Ubuntu health-watchdog must verify cios-scheduler health by reading local state files only. It must not start jobs, open network ports, or run a second Telegram poller. The watchdog accesses the scheduler state directory to inspect three key metrics: active timers, the last execution result, and missed run counts.

First, the watchdog reads the timer list to confirm scheduled jobs are registered. If the timer count is zero, the system flags a critical failure because no jobs are pending. Second, it checks the last result file for the most recent job outcome. A non-zero exit code or a "failed" status string triggers a warning. Third, it evaluates the missed run counter. If this value exceeds the defined threshold, the watchdog marks the scheduler as unhealthy.

Failure signals are categorized into two levels. A warning occurs when the last result is failed or the missed run count is between one and three. A critical failure occurs when the timer list is empty, the missed run count exceeds three, or the state files are unreadable due to permission errors. The watchdog logs these events locally to the system journal.

The channel-alert rule dictates that the watchdog sends a notification only on state transitions. It alerts when the system moves from healthy to warning or from warning to critical. It does not alert on repeated states to prevent spam. The alert message includes the specific failure signal, the timestamp, and the current missed run count. This design ensures the watchdog remains passive, consuming no CPU cycles for job execution and maintaining strict network isolation. It relies solely on file system reads, which are low-cost and safe for the t3.micro load guard. This approach aligns with the CIOS principle of additive changes, as it only reads existing state without modifying scheduler logic. The watchdog does not interact with the live bot, worker.py, or any production services. It operates independently, providing a clear signal for operator intervention when the scheduler deviates from expected behavior. This method supports the paper trading environment by ensuring monitoring does not interfere with live trading constraints.
