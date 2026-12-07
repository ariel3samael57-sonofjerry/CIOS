# Draft Spec For Ode Stepper Primitive In 

<!-- drafted by the CIOS dev queue (job #3137, model tier large); merged on green CI, reported -->
## Draft spec for ODE stepper primitive in Skynet stdlib
This section outlines a minimal ODE stepper primitive intended for the Skynet stdlib. The feature supports simulation stepping for future engineering applications under paper or testnet conditions only. No mainnet activity, real wallets, keys, secrets, or live orders are permitted at any stage.

The primitive provides basic numerical integration steps for ordinary differential equations. It accepts state vectors, time increments, and derivative functions as inputs. Output consists of updated state after each step. Implementation targets freestanding C11 sources in the kernel tree and remains additive only. Existing files such as kernel/evolve.c and kernel/learn.c supply related patterns for reuse.

Fallback model chain for generation uses cios-model first, followed by gemini, groq, openrouter, and local execution. All changes follow unified diff format when code is involved and respect t3.micro load limits. Documentation stays within 120 to 300 words, uses plain ASCII, and avoids any code fences or redundant text. The stepper remains experimental and logged under test_vectors category for outcome tracking.
