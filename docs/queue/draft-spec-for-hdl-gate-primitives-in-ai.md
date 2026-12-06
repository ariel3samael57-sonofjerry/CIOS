# Draft Spec For Hdl Gate Primitives In Ai

<!-- drafted by the CIOS dev queue (job #2213, model tier tiny); merged on green CI, reported -->
## Draft Spec for HDL Gate Primitives in AI Lang

This section outlines a minimal hardware description feature for the AI language in CIOS version 0.99.0. The addition targets testnet smart contract environments and future EDA tooling only. All work remains on paper or testnet. No mainnet deployment, real wallets, keys, or live operations are permitted at any stage.

The primitives extend the existing AI lang syntax with basic gate types such as AND, OR, NOT, XOR, and MUX. Each gate accepts fixed-width bit vectors and produces deterministic outputs suitable for simulation. Declarations stay within the current freestanding C11 kernel constraints found in kernel/ files. Integration occurs through the evolve and cc modules to keep changes additive.

Fallback model selection follows the ordered chain of cios-model, gemini, groq, openrouter, and local execution. This order ensures continued operation if any upstream service is unavailable. Generation of HDL descriptions must produce plain text netlists that can be validated against existing test vectors without new dependencies.

The feature supports only combinational logic in the first iteration. Sequential elements and clock domains are deferred. Documentation updates are limited to the queue directory. All patches must apply cleanly via git apply and preserve the 100 to 450 word limit for each new section.
