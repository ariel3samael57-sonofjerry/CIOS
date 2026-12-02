# Storage St5 Server Disk Reclamation Adam

<!-- drafted by the CIOS dev queue (job #1450, model tier mid); merged on green CI, reported -->
## STORAGE ST5: Server Disk Reclamation

To manage server disk space effectively, we will execute deletions based on the Adam-approved list provided by the Decisions board. This process includes removing stale tree queues (~2.1G), backup database files (queue.db.bak-* 102M), and other backup directories (server-backup-qemu 823M, backups/ small dirs 736M). Before proceeding, ensure all deletions are verified against the approved list.

After executing the deletions, monitor the queue health to confirm that the operations have been successful. Record the disk usage before and after the cleanup using the `df` command to validate the space recovery. Additionally, test the worker's ability to land jobs post-cleanup to ensure normal operation. It is crucial to avoid touching any items listed in the denylist during this process.

This task is part of the larger storage migration effort scheduled for December 2nd, 2026. Ensure all actions comply with the guidelines set forth and adhere to the timeline provided.
