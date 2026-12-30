# Draft Spec For Experiment Metadata Forma

<!-- drafted by the CIOS dev queue (job #17460, model tier tiny); merged on green CI, reported -->
## [requeue #8747] Draft spec for experiment metadata format in CIOS languages

This section defines the metadata schema for CIOS experiment logs. The format targets the kernel dataset tooling and must remain compatible with freestanding C11 constraints. Each experiment record requires a unique identifier, a timestamp, and a status field. The status field accepts only three values: pending, running, or complete. No additional states are permitted.

The metadata structure must be serializable to a compact binary format. This ensures minimal memory overhead on the t3.micro instance. The schema includes fields for the model identifier, the dataset hash, and the result summary. The dataset hash must be a SHA-256 digest of the input data. This guarantees reproducibility across runs.

Implementation must avoid dynamic allocation where possible. Use fixed-size buffers for string fields. The maximum length for any string field is 64 bytes. This limit prevents buffer overflows in the kernel environment. The metadata parser must validate all fields before processing. Invalid records are rejected and logged to the audit trail.

Tests must verify that the parser correctly handles valid and invalid inputs. A test case must fail if the metadata format is not implemented. This ensures the change is not a stub. The host gate must pass before merging. CI must be green. No secrets or keys are included in the metadata. The format is paper and testnet only. No mainnet operations are supported.

The fallback chain for model inference is gemini, then groq, then openrouter, then local. If a backend times out, the system fails over to the next remote. This prevents single-point failures. The metadata format must support logging which backend was used. This aids in debugging and performance analysis.

All changes must be minimal. Avoid redundant code. The diff must apply cleanly with git apply. No 3-way merges are allowed when blobs are missing. The document must stay within 100 to 450 words. Plain ASCII punctuation is required. No code fences are used in this specification. The goal is a robust, verifiable metadata format for CIOS experiments.
