# Specify Minimal Lsp Extension For Seal S

<!-- drafted by the CIOS dev queue (job #7399, model tier large); merged on green CI, reported -->
## Specify minimal LSP extension for SEAL syntax

This toolchain planning item defines a minimal Language Server Protocol extension to support SEAL syntax validation inside the CIOS kernel. All work remains restricted to paper or testnet environments. No mainnet activity, real wallets, keys, or live orders are permitted at any stage. The implementation uses the cios-model with an explicit fallback chain of gemini followed by groq, then openrouter, and finally a local instance when prior options are unavailable.

The extension must embed real logic directly in the target file rather than stubs, comment placeholders, or scaffolding changes. Tests are required that fail in the absence of the modification and pass once the logic is present. Completion occurs only after the host gate succeeds and CI reports green status. Evidence consists of captured test output together with the exact unified diff that produced the passing result.

The specification limits scope to core LSP methods for syntax checking and symbol resolution. It avoids unrelated features such as formatting or refactoring. Changes follow additive-only rules for documentation and respect load constraints on the target hardware. All steps prioritize the smallest complete solution that satisfies the acceptance criteria without redundant calls or repeated attempts.
