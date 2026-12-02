# Scheduler Evolve Lockstep Runbook

<!-- drafted by the CIOS dev queue (job #479, model tier mid); merged on green CI, reported -->
## Evolve Lockstep Cutover Runbook

This runbook documents the migration of the evolve process from the legacy 02:15 ET cron line to the cios-evolve.timer unit. The cutover requires synchronized actions by two agents: Muse enables the timer, and Grok deletes the cron line. These actions must occur simultaneously to prevent duplicate executions or service gaps.

Prechecks must be completed before initiating the cutover. Verify that the cios-evolve.timer unit file exists and is syntactically valid. Confirm that the underlying service unit is enabled and active. Ensure that the current cron line is present and scheduled for 02:15 ET. Check system logs for any recent evolve failures. Validate that the host has sufficient disk space and that the t3.micro load guard is not triggered. Confirm that no local LLM inference is running alongside the evolve process.

The exact commands for the cutover are as follows. First, Muse executes the command to enable the timer unit. This action schedules the next run according to the timer configuration. Simultaneously, Grok executes the command to remove the specific cron line from the crontab. The deletion must target only the 02:15 ET entry to avoid affecting other scheduled tasks. Both agents must confirm successful execution of their respective commands.

Rollback procedures are defined in case of failure. If the timer does not trigger as expected, Muse disables the timer unit. Grok restores the original cron line to the crontab. Verify that the cron line is active and that the timer is disabled. Monitor the next scheduled run to ensure the legacy path functions correctly.

To confirm a single run after cutover, check the system journal for the timer activation event. Verify that the service started and completed successfully. Ensure that no duplicate runs occurred from the cron line. Confirm that the output logs match the expected format. This verification step ensures that the migration was successful and that the evolve process is now managed exclusively by the timer unit. Do not enable the timer or delete the cron line during this documentation job. This is a paper trading exercise only. No production changes are made.
