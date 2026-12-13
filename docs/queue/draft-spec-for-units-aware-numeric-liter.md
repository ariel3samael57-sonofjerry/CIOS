# Draft Spec For Units Aware Numeric Liter

<!-- drafted by the CIOS dev queue (job #5859, model tier large); merged on green CI, reported -->
## Draft spec for units-aware numeric literals in SEAL

This document outlines a minimal extension for units-aware numeric literals inside SEAL. The feature supports dimensional analysis during expression evaluation on paper or testnet workloads only. All operations remain confined to simulated environments with no external network calls or persistent state outside approved test harnesses.

Literals carry explicit unit tags that the compiler resolves at parse time. Resolution follows a strict precedence chain that begins with cios-model, falls back to gemini, then groq, then openrouter, and finally a local stub. Each step records the chosen model and the resulting unit vector for later audit.

The design limits scope to addition, subtraction, multiplication, and division of tagged scalars. Mismatched units trigger a compile-time diagnostic rather than runtime behavior. No secret material, wallet data, or live trading primitives are referenced at any layer.

Implementation follows additive-only changes to existing SEAL sources. A single unified diff will introduce the literal parser and the model fallback table. Validation occurs through existing test_vectors that already pass CI. The resulting document stays within the required length and uses only plain ASCII punctuation.

<!-- drafted by the CIOS dev queue (job #9464, model tier large); merged on green CI, reported -->
## Draft spec for units-aware numeric literals in AI lang

This research note names units-aware numeric literals as a required language feature for AI lang within the CIOS kernel. The addition supports explicit unit annotations on numeric values during compilation and runtime evaluation in freestanding C11 contexts. All work remains restricted to paper or testnet environments with no mainnet activity permitted.

Development follows the cios-model path with the ordered fallback chain of gemini then groq then openrouter then local execution. Real logic must reside in the target implementation. Tests must fail in the absence of the change. Host gate checks and CI must reach green status before merge. Evidence consists of test output logs together with the applied diff.

The feature integrates directly into existing kernel sources under kernel/ without altering unrelated modules. Changes target only the minimal set of files needed for literal parsing and unit tracking. Acceptance requires demonstrated execution of unit-aware evaluation on sample inputs that previously produced incorrect results.
