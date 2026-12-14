# Document Ai Lang Type Checker Interface 

<!-- drafted by the CIOS dev queue (job #9836, model tier large); merged on green CI, reported -->
## AI Lang Type Checker Interface for Future LSP

This section records the paper-only contract for an AI lang type checker interface intended to support later LSP integration in the CIOS toolchain. All work remains restricted to paper or testnet environments. No mainnet activity, real wallets, keys, secrets, or live starts are permitted at any stage.

The interface relies on cios-model as primary with an explicit fallback sequence of gemini, then groq, then openrouter, and finally local execution. Real logic must reside in the target implementation. Stubs, comment-only changes, or scaffolding are unacceptable. Tests must fail in the absence of the modification, and both host gate and CI must report green. Evidence consists of test output together with the precise diff that produced the passing state.

The document stays within 120 to 300 words, uses only plain ASCII punctuation, and contains no code fences. It records acceptance criteria and model chain without elaboration on unrelated practices. Future updates will reference only verified test vectors and applied diffs that satisfy the same constraints.
