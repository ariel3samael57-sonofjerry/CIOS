# Draft Spec For Hdl Gate Primitives In Se

<!-- drafted by the CIOS dev queue (job #3083, model tier mid); merged on green CI, reported -->
## Draft spec for HDL gate primitives in SEAL

This section outlines language capability research for EDA tooling within the CIOS kernel environment. The focus remains on paper or testnet evaluation of gate primitives expressed through SEAL constructs. All work stays limited to simulation and static analysis paths with no deployment to live systems.

Core primitives include basic logic gates such as AND, OR, NOT, NAND, NOR, XOR, and XNOR. Each primitive maps to a minimal SEAL function signature that accepts fixed-width bit vectors and returns a single result bit. Composition rules require explicit wiring of inputs to outputs without implicit state. Timing annotations attach only as optional metadata for later scheduling passes.

Fallback model selection follows the defined chain of cios-model, gemini, groq, openrouter, and local execution. Every generated description undergoes length and token checks before acceptance. Documents produced under this spec must begin with a level-two heading, remain between 120 and 300 words, and employ only plain ASCII punctuation. No embedded code blocks or external references appear in the final text.
