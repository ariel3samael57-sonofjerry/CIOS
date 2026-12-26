# Phase Now Job Queue And Dec 1 Merges Queue Is Live 20 Minute Dev Cycle 3 Jobs 43

<!-- drafted by the CIOS dev queue (job #529, model tier mid); merged on green CI, reported -->
## Phase now: Job queue and Dec1 merges - Queue is live (20-minute dev-cycle, 3 jobs)

The current queue holds 438 jobs on disk and is configured to process at most three jobs per 20-minute cycle. All pull requests are frozen until 2026-12-01T06:00ET, and local merges will occur on the ec2/local-main-dec1 branch. The next safe, testable step is to validate that the queue respects the cycle limits and that job execution remains deterministic under paper-trading conditions.

1. **Dry-run validation** - Spin up a temporary instance of the queue runner on a test VM that mirrors the ec2/local-main-dec1 environment. Feed it a subset of the 438 jobs and confirm that no more than three jobs start within any 20-minute window. Verify that the job status transitions (queued  running  completed) are logged correctly.

2. **Resource guard** - Enable the t3.micro load guard on the test instance to ensure that the queue does not exceed the allowed CPU and memory thresholds. If the guard triggers, automatically pause the queue until resources free up, then resume.

3. **CI integration** - Add a lightweight CI job that runs the dry-run script against the current job set. The job should fail if the cycle limit is breached or if any job exits with an error. This CI job must run on the existing CI infrastructure and must not alter any production data.

4. **Rollback plan** - In case the dry-run reveals a regression, revert the queue configuration to the last known good state stored in the versioned configuration directory. No secrets or new ports are introduced during this process.

5. **Documentation update** - Record the dry-run results and any configuration changes in the same markdown file, keeping the section concise and within 120-300 words. This ensures traceability and compliance with the CIOS development-practice lessons.
