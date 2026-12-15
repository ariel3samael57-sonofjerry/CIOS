# Write Design Doc For Dimensional Analysi

<!-- drafted by the CIOS dev queue (job #13042, model tier large); merged on green CI, reported -->
## Design for Dimensional Analysis Units in CIOS Contracts

This research document outlines a units feature for dimensional analysis inside CIOS contracts. The feature targets kernel-level support for type-safe quantity tracking during contract evaluation on paper or testnet environments only. Implementation uses the cios-model inference path with ordered fallback to gemini, groq, openrouter, and local execution when remote endpoints are unavailable.

Core logic adds a compile-time unit registry and runtime conversion checks inside the contract interpreter. Each numeric value carries an associated dimension tag drawn from a fixed set of base units. Operations validate dimensional compatibility before arithmetic proceeds, rejecting mismatched operands at evaluation time. No placeholder functions or comment-only sections are permitted in the final target.

Test cases must exercise both valid conversions and deliberate mismatch failures. Existing contract test suites will fail until the registry and checker are present. Host gate verification plus full CI run must complete green before merge. Evidence consists of captured test output showing the new failures resolved and the exact unified diff that introduced the registry plus checker.

The plan keeps changes additive, limits scope to the contract execution path, and records results for later review. All work stays within documented CIOS constraints for testnet artifacts.
