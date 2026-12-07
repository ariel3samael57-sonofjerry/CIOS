# Storage St4 Post Cutover Drive Backup Re

<!-- drafted by the CIOS dev queue (job #1449, model tier mid); merged on green CI, reported -->
## STORAGE ST4: Post-Cutover Drive Backup Retirement + HF-Only Restore Proof

After December 18th, the daily Drive backup copies will transition to a weekly schedule. This ensures that we maintain sufficient backups while reducing storage overhead.

To verify the integrity and availability of our backups, the following steps will be taken:

1. **Retirement Verification**: Each day after the cutover, the system will automatically retire the daily Drive backup copies. This process is automated to ensure consistency and reliability.

2. **Backup Key Confirmation**: A scheduled task will check for the presence of the `backup-hf-private` key on the EC2 copy. This key is essential for ensuring that all necessary data is securely stored and accessible.

3. **Full Restore Test**: On December 2nd at 04:30 ET, a full restore will be initiated using only the High-Frequency (HF) backup. This test is critical to validate that the backup process is functioning correctly and that the restored system matches the original configuration.

4. **Validation Checks**: Following the restore, the system will perform several checks:
   - Verify that the SHA256SUMS match, ensuring the integrity of the restored files.
   - Conduct a QEMU boot smoke test to ensure that the system boots successfully.
   - Confirm that the Drive cadence has been updated according to the new schedule.

These steps are part of a larger migration plan detailed in the `hf-storage-migration-2026-12-02` document. The goal is to ensure that our storage infrastructure remains robust and reliable, providing a seamless experience for users during and after the cutover.
