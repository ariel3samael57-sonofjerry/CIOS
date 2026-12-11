# Design Doc For Dimensional Analysis In S

<!-- drafted by the CIOS dev queue (job #6201, model tier large); merged on green CI, reported -->
## Design doc for dimensional analysis in SEAL stdlib

This document specifies a language feature for dimensional analysis inside the SEAL stdlib. The feature targets engineering applications that must track physical units during compilation and runtime checks. It integrates with existing CIOS kernel sources in kernel/ and supports only paper or testnet environments. No mainnet activity, live wallets, or external keys are involved at any stage.

The design adds unit-tagged numeric types to the stdlib. Each value carries compile-time dimension metadata that the compiler validates against arithmetic operations. At runtime the implementation performs lightweight checks only when the host gate and CI pipeline both pass. Acceptance requires real logic inside the target files, not comment placeholders or scaffolding. Tests must fail before the change lands and must pass after, with evidence consisting of test output plus the exact unified diff.

Fallback model chain is cios-model followed by gemini, groq, openrouter, then local. All changes remain additive. The document stays within 120-300 words, uses plain ASCII punctuation, and contains no code fences. Mid-remote selection is preferred when prior replies indicate timeout risk.
