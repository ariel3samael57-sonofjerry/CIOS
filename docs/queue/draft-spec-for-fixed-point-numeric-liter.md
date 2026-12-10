# Draft Spec For Fixed Point Numeric Liter

<!-- drafted by the CIOS dev queue (job #5823, model tier large); merged on green CI, reported -->
## Draft spec for fixed-point numeric literals in AI lang

This specification outlines fixed-point numeric literals for AI lang within CIOS 0.99.0. The format enables future numerics rigor while remaining limited to paper and testnet use. No mainnet activity, real wallets, keys, secrets, or live orders are allowed.

Literals consist of an integer part, a decimal point, a fractional part, and a scale suffix such as q16 or q32. The suffix declares the number of fractional bits stored as a scaled integer. Parsing is performed by the kernel shell compiler at build time to produce portable results across x86-64, aarch64, and riscv64 targets.

The cios-model handles generation and review through the ordered fallback chain of gemini, groq, openrouter, and local execution. All validation stays within synthetic test vectors and paper fitness modules. Changes follow additive-only rules and require green CI status before merge. The design avoids floating-point instructions and integrates directly with existing evolve and journal components for consistent evaluation.
