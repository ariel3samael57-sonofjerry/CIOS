# Add No Waste Guard Static Check That Eve

<!-- drafted by the CIOS dev queue (job #1701, model tier mid); merged on green CI, reported -->
## Add no-waste guard: static check that every pending-return path in worker.py respects max_attempts, plus a monitor metric counting pending jobs with attempts>=5

To ensure CIOS operates efficiently without waste, we need to implement a no-waste guard in `worker.py`. This involves:

1. **Static Check**: Scan `worker.py` for all paths where tasks are marked as `pending` (or similar states indicating they might be requeued). Ensure each of these paths includes a check against `max_attempts`. If any path lacks this check, the build should fail.

2. **Monitor Metric**: Introduce a new metric in `queue-flow-watch` named `pending_attempts_ge5` to count jobs that have attempted more than five times. Alert if this metric remains non-zero for two consecutive checks.

3. **Self-Improvement**: When modifying `worker.py` or addressing model timeouts, review and update jobs tagged with patterns like `jobs-retry-forever-*` and `xai-burn-throughput-*` to incorporate the necessary checks.

By implementing these measures, we can prevent unnecessary retries and ensure that our system operates efficiently, adhering to Adam's no-waste directive.
