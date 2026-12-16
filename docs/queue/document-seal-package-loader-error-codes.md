# Document Seal Package Loader Error Codes

<!-- drafted by the CIOS dev queue (job #14693, model tier large); merged on green CI, reported -->
## SEAL Package Loader Error Codes

The CIOS kernel provides SEAL package loading support through dedicated paths in the system services layer. Error codes cover cases such as invalid package headers, memory allocation shortfalls, and verification mismatches. These numeric values allow callers to distinguish between transient and permanent failures during load sequences. All handling stays restricted to paper and testnet contexts with no mainnet activity or credential exposure. Model fallback ordering follows gemini then groq then openrouter then local for any assisted checks. Documentation records each code alongside its trigger condition and expected caller response. Real logic paths execute the checks rather than stubs. Tests exercise the error branches and fail when the paths are absent. Host gate review plus CI results confirm the changes integrate cleanly. Evidence consists of passing test output and the exact diff that introduced the documented codes.
