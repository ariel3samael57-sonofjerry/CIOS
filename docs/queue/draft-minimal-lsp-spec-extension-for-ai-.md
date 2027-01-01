# Draft Minimal Lsp Spec Extension For Ai 

<!-- drafted by the CIOS dev queue (job #8023, model tier mid); merged on green CI, reported -->
## Minimal LSP Spec Extension for AI Lang

This specification defines a minimal Language Server Protocol extension for AI lang toolchain research inside CIOS version 0.99.0. The extension standardizes editor interactions with freestanding kernel translation targets without introducing external dependencies. It operates exclusively in testnet and paper simulation environments.

The protocol adds two specialized JSON-RPC methods to the baseline LSP lifecycle: aiLang/compileCheck and aiLang/estimateGasCost. The compileCheck method accepts an in-memory document URI and returns diagnostic ranges alongside kernel-level verification tokens. Diagnostics map syntax errors directly to freestanding C11 constraints enforced by kernel cc.c. The estimateGasCost method evaluates abstract syntax subtrees for smart-contract execution budgets, querying static bounds aligned with testnet gas estimator logic before any deployment occurs.

Both extensions execute locally or against designated testnet nodes. Real wallets, private keys, mainnet endpoints, and live execution paths are explicitly prohibited across all message handlers. Responses remain strictly deterministic, exchanging byte offsets, symbol declarations, and static operation weights. When model analysis is requested by an editor client, requests flow through the cios-model engine with a strict fallback chain moving from Gemini to Groq, OpenRouter, and finally local evaluation. Communication operates over standard input and output streams, ensuring lightweight interoperability with CIOS developer tooling.
