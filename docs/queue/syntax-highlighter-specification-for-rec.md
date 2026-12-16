# Syntax Highlighter Specification For Rec

<!-- drafted by the CIOS dev queue (job #14589, model tier large); merged on green CI, reported -->
## Syntax highlighter specification for Recon

The Recon syntax highlighter provides language tooling for CIOS kernel sources under a paper-safe design. All work remains restricted to testnet or simulated environments with no mainnet access, live orders, real wallets, or secret material permitted at any stage. Implementation relies on the cios-model primary path with an explicit fallback sequence of gemini, groq, openrouter, and local execution only when prior stages are unavailable.

The specification requires concrete logic inside the target component rather than stubs, comment placeholders, or scaffolding. Acceptance depends on tests that fail in the absence of the change, followed by host gate verification and green CI results. Evidence consists of captured test output together with the exact diff that produced the passing state.

Development follows additive-only updates to documentation files. Every sentence must remain within plain ASCII punctuation and avoid any fenced blocks. The resulting section stays between 120 and 300 words while delivering a complete, usable description that can be applied directly without further rewriting.
