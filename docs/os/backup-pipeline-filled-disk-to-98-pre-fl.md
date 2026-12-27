# Backup Pipeline Filled Disk To 98 Pre Fl

<!-- drafted by the CIOS dev queue (job #15270, model tier mid); merged on green CI, reported -->
## Design

The backup pipeline previously failed by filling the target disk to 98 percent capacity. This design introduces a mandatory pre-flight space check that calculates the exact byte size of the source data before initiating any transfer. The system queries the target filesystem for available free space and compares it against the required size plus a safety margin. If the available space is insufficient, the pipeline aborts immediately with a clear error message, preventing partial writes and disk saturation.

To address the duplicate copy issue, the pipeline now implements a content-addressed verification step. Before copying a file, it computes a cryptographic hash of the source file and checks if a file with the same hash already exists in the target directory. If a match is found, the copy operation is skipped, and the existing file is retained. This ensures that repeated backup runs do not consume additional disk space for identical data.

The implementation modifies the backup orchestration logic to include these checks. The pre-flight check runs as a separate stage before the transfer stage. The duplicate check runs per-file during the transfer stage. Both checks are logged to the system journal for auditability.

Tests verify that the pipeline aborts when the target disk is nearly full. Tests also verify that duplicate files are not copied twice. The host gate ensures that the backup pipeline does not exceed the configured disk usage limit. CI runs these tests on every change to the backup module. The diff shows the addition of the space check function and the hash comparison logic. The test output confirms that the pipeline fails safely when space is low and skips duplicates correctly. This design ensures reliable backups without risking disk exhaustion or unnecessary storage consumption.
