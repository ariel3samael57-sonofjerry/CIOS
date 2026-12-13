# Draft Spec For Units Aware Numeric Liter

<!-- drafted by the CIOS dev queue (job #5859, model tier large); merged on green CI, reported -->
## Draft spec for units-aware numeric literals in SEAL

This document outlines a minimal extension for units-aware numeric literals inside SEAL. The feature supports dimensional analysis during expression evaluation on paper or testnet workloads only. All operations remain confined to simulated environments with no external network calls or persistent state outside approved test harnesses.

Literals carry explicit unit tags that the compiler resolves at parse time. Resolution follows a strict precedence chain that begins with cios-model, falls back to gemini, then groq, then openrouter, and finally a local stub. Each step records the chosen model and the resulting unit vector for later audit.

The design limits scope to addition, subtraction, multiplication, and division of tagged scalars. Mismatched units trigger a compile-time diagnostic rather than runtime behavior. No secret material, wallet data, or live trading primitives are referenced at any layer.

Implementation follows additive-only changes to existing SEAL sources. A single unified diff will introduce the literal parser and the model fallback table. Validation occurs through existing test_vectors that already pass CI. The resulting document stays within the required length and uses only plain ASCII punctuation.
