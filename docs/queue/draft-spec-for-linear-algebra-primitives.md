# Draft Spec For Linear Algebra Primitives

<!-- drafted by the CIOS dev queue (job #3597, model tier large); merged on green CI, reported -->
## Draft spec for linear algebra primitives in SEAL stdlib (ENGRES)

This section defines a minimal set of linear algebra primitives for the SEAL stdlib to support capability closure in simulation applications. The primitives enable matrix and vector operations required by paper-only test environments. All work remains restricted to testnet and simulation contexts with no connection to live systems or external assets.

Primitives include basic vector addition, scalar multiplication, matrix transposition, and dot product computation. Each function accepts fixed-size arrays and returns results through explicit output parameters. Error conditions are signaled by return codes only. No dynamic allocation occurs inside the primitives.

Implementation targets freestanding C11 compilation under the existing kernel constraints. Fallback model selection follows the ordered chain of cios-model, gemini, groq, openrouter, and local execution when needed. All generated artifacts undergo the standard CI gate before merge.

The design keeps total source growth under 200 lines and avoids any external dependencies. Documentation for each primitive lists exact argument types, return values, and worst-case cycle counts measured on the reference platform. Future extensions require new milestones and separate review.
