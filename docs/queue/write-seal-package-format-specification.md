# Write Seal Package Format Specification

<!-- drafted by the CIOS dev queue (job #6193, model tier large); merged on green CI, reported -->
## Write SEAL package format specification

The SEAL package format defines a minimal structure for package manager operations in the CIOS kernel. Each package begins with a fixed metadata header that records version, size, and checksum fields. Payload sections follow in strict sequence to hold code, resources, and dependency lists. All entries remain additive only, preserving prior drive contents without overwrite. Validation occurs through host gate checks and test runs that must fail before any change is accepted. The design stays limited to paper and testnet use with no external live connections. Model selection follows the ordered fallback chain of gemini, groq, openrouter, and local when required. Real logic must exist in the target modules rather than comments or placeholders. Evidence consists of test output together with the exact diff that produces a green CI result. The format avoids redundant fields to keep total size small and verifiable.
