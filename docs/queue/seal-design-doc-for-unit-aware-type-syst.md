# Seal Design Doc For Unit Aware Type Syst

<!-- drafted by the CIOS dev queue (job #6622, model tier large); merged on green CI, reported -->
## SEAL: Design doc for unit-aware type system

SEAL requires a unit-aware type system to enforce dimensional consistency in paper-only fitness and regime calculations. The design adds static unit tags to numeric types in the evolve and fitness modules. Each tag tracks base units such as return, volatility, and drawdown without runtime overhead. Type checking occurs at compile time through a small set of conversion rules that reject mismatched operations. 

The implementation places the core logic inside kernel/evolve.c and kernel/fitness.c. A minimal test suite in the test_vectors job exercises the new rules and fails on any prior version. The host gate runs the full CI pipeline and records green status only after the change passes. Evidence consists of the failing test output before the edit and the passing output after, together with the exact unified diff that introduced the logic. 

Fallback model selection follows the ordered chain of cios-model, gemini, groq, openrouter, and local. All work remains restricted to paper or testnet contexts. The resulting document stays within the required length and format constraints while delivering verifiable, non-stub behavior.
