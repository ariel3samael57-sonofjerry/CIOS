# Sanitize Branch Slugs And Isolate Per Jo

<!-- drafted by the CIOS dev queue (job #3211, model tier mid); merged on green CI, reported -->
## Sanitize branch slugs and isolate per-job ingest failures

The design isolates job ingest paths so that malformed branch names or partial outputs from one task cannot propagate into shared state or later pipeline stages. Each incoming job receives a sanitized slug derived only from its declared identifier and timestamp. The slug is validated against a strict character set before any file write or branch reference is created. Failures during ingest are captured in a dedicated per-job ring buffer that is discarded on job completion or explicit reset. This buffer never mixes with the main journal or scheduler queues. 

Validation occurs before any merge decision or CI trigger. If a slug fails the check the job is marked failed and its artifacts are quarantined under a separate directory tree that the build system ignores. Isolation extends to error reporting: only the final status byte reaches the central ledger while raw input data stays local to the job context. The approach reduces cross-job contamination and keeps the main kernel sources free of transient test or documentation noise. All operations remain additive and respect the existing load guard on the host.
