# Draft Spec For Fixed Point Numerics In A

<!-- drafted by the CIOS dev queue (job #9922, model tier large); merged on green CI, reported -->
## Draft spec for fixed-point numerics in AI lang

This document defines fixed-point numerics support inside AI lang for engineering calculators. All arithmetic uses 32-bit signed integers with a fixed 16-bit fractional part. Addition and subtraction operate directly on the integer representation. Multiplication and division scale results to preserve the fractional bits without floating-point instructions. Saturation clamps values at the representable bounds instead of wrapping. Comparisons treat the values as fixed-point quantities. The implementation targets kernel sources only and remains restricted to paper or testnet environments. No mainnet activity, real wallets, keys, or live orders are permitted at any stage.

Development follows the cios-model with the fallback chain gemini, then groq, then openrouter, then local. Real logic must reside in the target file. Stubs, comment-only changes, or scaffolding are unacceptable. Tests must fail before the change and pass after it. Host gate checks and CI must both report green. Evidence consists of the failing test output, the passing test output, and the unified diff that produced the result. The spec avoids redundant prose and keeps every sentence necessary for the acceptance criteria.
