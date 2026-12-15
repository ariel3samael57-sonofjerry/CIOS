# Draft Spec For Vector Cross Product And 

<!-- drafted by the CIOS dev queue (job #12988, model tier large); merged on green CI, reported -->
## Draft spec for vector cross-product and norm in AI lang

This section defines a minimal numeric extension for vector operations inside AI lang contracts running on CIOS 0.99.0. The target functions compute the three-dimensional cross product and Euclidean norm using only fixed-point arithmetic already present in kernel/evolve.c and kernel/fitness.c. All work remains restricted to paper or testnet environments. No mainnet activity, wallets, or keys are referenced.

Implementation must reside in a new file under kernel/ that exports two pure functions. The cross-product routine accepts two length-three arrays and returns their perpendicular vector. The norm routine accepts one length-three array and returns its magnitude scaled to milli-units. Both must contain executable logic; placeholder comments or empty bodies are rejected.

Development follows the documented fallback chain: cios-model first, then gemini, groq, openrouter, and finally a local build. Acceptance requires that unit tests exercising the new routines fail before the change and pass after it. Host gate checks plus full CI must report green. Evidence consists of captured test output together with the exact unified diff that introduced the routines.

The resulting document stays between 120 and 300 words, uses only ASCII punctuation, and contains no code fences.
