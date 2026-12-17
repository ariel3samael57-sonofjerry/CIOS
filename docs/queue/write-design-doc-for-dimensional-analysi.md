# Write Design Doc For Dimensional Analysi

<!-- drafted by the CIOS dev queue (job #13042, model tier large); merged on green CI, reported -->
## Design for Dimensional Analysis Units in CIOS Contracts

This research document outlines a units feature for dimensional analysis inside CIOS contracts. The feature targets kernel-level support for type-safe quantity tracking during contract evaluation on paper or testnet environments only. Implementation uses the cios-model inference path with ordered fallback to gemini, groq, openrouter, and local execution when remote endpoints are unavailable.

Core logic adds a compile-time unit registry and runtime conversion checks inside the contract interpreter. Each numeric value carries an associated dimension tag drawn from a fixed set of base units. Operations validate dimensional compatibility before arithmetic proceeds, rejecting mismatched operands at evaluation time. No placeholder functions or comment-only sections are permitted in the final target.

Test cases must exercise both valid conversions and deliberate mismatch failures. Existing contract test suites will fail until the registry and checker are present. Host gate verification plus full CI run must complete green before merge. Evidence consists of captured test output showing the new failures resolved and the exact unified diff that introduced the registry plus checker.

The plan keeps changes additive, limits scope to the contract execution path, and records results for later review. All work stays within documented CIOS constraints for testnet artifacts.

<!-- drafted by the CIOS dev queue (job #15243, model tier large); merged on green CI, reported -->
## Dimensional Analysis Checker Design for Skynet

The dimensional analysis checker extends Skynet language capability for STEM tooling inside the CIOS kernel. It validates units and dimensions on numeric expressions during compilation and runtime checks. The checker operates on fixed-point and floating values already present in kernel modules such as fitness and paper risk calculations. Integration occurs through the existing cc compiler pipeline and the evolve fitness path. All checks remain confined to paper or testnet contexts with no external network calls or live execution. The design reuses the current callgraph export and static analysis hooks to avoid new data structures. Acceptance requires that tests exercising mismatched dimensions fail before the change and pass after it. Host gate verification plus full CI must report green. Evidence consists of captured test output together with the minimal unified diff that introduces the logic. The implementation stays additive, targets the Skynet path first, and falls back through the defined model chain only when needed. Total scope is limited to the checker itself and its direct test coverage.
