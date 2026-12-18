# Draft Spec For Dimensional Analysis Type

<!-- drafted by the CIOS dev queue (job #7337, model tier large); merged on green CI, reported -->
## Draft spec for dimensional analysis types in AI lang

This section defines language capability design for engineering tasks inside CIOS version 0.99.0. All work remains restricted to paper or testnet environments. No mainnet activity, real wallets, keys, secrets, or live-start commands are permitted at any stage. The implementation relies on the cios-model primary path with an explicit fallback sequence of gemini, groq, openrouter, and local execution when prior options are unavailable.

Acceptance requires concrete logic placed directly in the target file rather than stubs, comments, or scaffolding. Tests must demonstrate failure in the absence of the change and pass once the logic is present. Every modification must clear the host gate plus full CI before it is considered complete. Evidence consists of captured test output together with the exact diff that produced the passing state.

The design favors additive changes only and insists on minimal, recountable edits that apply cleanly. Remote evaluation paths are selected over local shortcuts when recent attempts have shown instability. All resulting documents begin with a level-two heading, remain between 120 and 300 words, and employ plain ASCII punctuation without any fenced sections.

<!-- drafted by the CIOS dev queue (job #16194, model tier large); merged on green CI, reported -->
## Draft spec for dimensional analysis types in Skynet

This section defines dimensional analysis types for Skynet engineering capability roadmap items. All work remains restricted to paper or testnet environments. No mainnet activity, real wallets, keys, secrets, or live starts are permitted at any stage.

Implementation uses the cios-model with the specified fallback chain of gemini, then groq, then openrouter, then local execution. The target must contain real logic rather than stubs, comments, or scaffolding. Tests must fail in the absence of the change. Host gate checks plus CI must reach green status. Evidence consists of test output together with the applied diff.

The document stays within 120 to 300 words and uses only plain ASCII punctuation without code fences. It begins with a level-two heading and supplies a usable plan that avoids junk patches. Changes follow additive drive rules and unified diff format when code is involved. Scheduler priorities favor test vectors and milestone items that have recorded prior success rates. All steps respect load guards and require recountable hunks for any patch.
