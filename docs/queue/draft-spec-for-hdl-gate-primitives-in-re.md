# Draft Spec For Hdl Gate Primitives In Re

<!-- drafted by the CIOS dev queue (job #6060, model tier large); merged on green CI, reported -->
## Draft spec for HDL gate primitives in Recon language

This paper-only research document defines a minimal specification for HDL gate primitives in the Recon language aimed at future EDA tooling. All activity stays limited to testnet and simulation. No mainnet, live hardware, or production use applies. The primitives cover core logic elements including AND, OR, NOT, XOR, and basic sequential elements with support for fixed-point checks. They align with existing CIOS kernel gate patterns for verification consistency. The spec requires real logic in the target implementation. Tests must fail without the update and pass after it. Evidence takes the form of test output plus the applied change record. Development follows additive-only rules with CI checks required before any merge. The document targets 120 to 300 words and uses plain factual sentences without code blocks. It supports host gate validation and green CI status.
