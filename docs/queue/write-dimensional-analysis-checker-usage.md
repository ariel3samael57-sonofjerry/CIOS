# Write Dimensional Analysis Checker Usage

<!-- drafted by the CIOS dev queue (job #6022, model tier large); merged on green CI, reported -->
## Dimensional Analysis Checker Usage in SEAL for Physics Simulations

The dimensional analysis checker supports unit naming in SEAL for paper-only physics simulations on the CIOS kernel. Researchers assign explicit names to base and derived units before running models. The checker validates all expressions against these names to catch mismatches early. This occurs through calls in the evolve and paper fitness modules. Named units improve traceability during multi-objective tests and regime analysis. The feature runs in testnet conditions only and avoids any live execution paths. Model fallback uses gemini first then groq then openrouter then local inference. Acceptance requires the checker to reject invalid combinations while passing valid named cases. Evidence comes from test output showing failures without the naming logic and success after integration. The approach aligns with CI green requirements and additive documentation rules. It aids engineering research without introducing runtime overhead or external dependencies.
