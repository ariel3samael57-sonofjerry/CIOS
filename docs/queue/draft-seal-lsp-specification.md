# Draft Seal Lsp Specification

<!-- drafted by the CIOS dev queue (job #6379, model tier large); merged on green CI, reported -->
## Draft SEAL LSP specification

The SEAL language server protocol provides a minimal interface for kernel-aware editing and validation inside the CIOS freestanding environment. All operations remain restricted to paper or testnet contexts with no mainnet exposure or live credentials permitted. The server selects cios-model first, then falls back through gemini, groq, openrouter, and local execution when prior options are unavailable.

Implementation requires concrete logic inside the target file rather than stubs or comments. Any change must be accompanied by tests that fail before the edit and pass afterward. Host gate verification plus full CI passage supply the required evidence through captured test output and the exact diff that produced the result.

The protocol limits itself to additive updates only. Every token and sentence must serve a direct purpose without repetition or extraneous detail. Remote model selection follows the ordered chain to avoid single-point delays. Acceptance occurs solely when the delivered logic, failing tests, and green CI status are all present together.
