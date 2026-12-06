# Fix Auto Ingest Markers For Skipped Runn

<!-- drafted by the CIOS dev queue (job #2005, model tier mid); merged on green CI, reported -->
## Fixing Auto-Ingest Markers for Skipped Running Colab Replies

To address issue b65, we have implemented a change to prevent the ingestion of markers for replies that have been skipped due to being claimed by queue workers (in a running state). This ensures that such replies remain retryable and will be processed during subsequent ingest passes.

The fix involves modifying the `cios-t4-auto-ingest` script to skip writing ingested markers for jobs that are currently claimed or in other states. Additionally, we have introduced a new state for claimed jobs, making them "ingest-owned," which prevents further claims while the ingestion process is ongoing.

A regression test has been added to verify that replies for running jobs remain retryable and are correctly processed during subsequent ingest cycles. This ensures that the fix resolves the issue without introducing any unintended side effects.
