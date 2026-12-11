# Engres Dimensional Analysis Checker Exte

<!-- drafted by the CIOS dev queue (job #8371, model tier large); merged on green CI, reported -->
## ENGRES: Dimensional analysis checker extension spec for SEAL

ENGRES provides a dimensional analysis checker for the SEAL language in STEM applications. The extension adds support for unit consistency checks during expression evaluation in paper and testnet environments only. Implementation uses the cios-model with the specified fallback chain of gemini, groq, openrouter, and local execution. Real logic resides in the target module with no stubs or comment placeholders. Tests must fail without the extension and pass after the change, followed by host gate verification and CI green status. Evidence consists of test output logs and the exact diff that produced the result. The design follows additive drive rules and avoids any mainnet, wallet, key, or live-order references. All changes remain within kernel sources and documentation paths. Acceptance requires measurable fitness improvement on the relevant scheduler metrics.
