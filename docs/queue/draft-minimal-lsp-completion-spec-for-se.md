# Draft Minimal Lsp Completion Spec For Se

<!-- drafted by the CIOS dev queue (job #5604, model tier large); merged on green CI, reported -->
## Draft minimal LSP completion spec for SEAL

This section outlines a minimal Language Server Protocol completion layer for SEAL in the CIOS kernel. The design stays paper-only and testnet focused with no mainnet exposure or live credentials. Completion requests route first through cios-model then fall back to gemini, groq, openrouter, and finally a local instance when prior options return errors or exceed latency bounds. 

The server exposes only three LSP methods: initialize, textDocument/completion, and shutdown. Completions return at most ten items per request, each limited to identifier strings drawn from the current SEAL symbol table. No snippets, no documentation fields, and no resolve requests are supported. Context is restricted to the preceding 128 tokens within the open buffer. 

All responses carry a paper-only marker and omit any wallet, key, or trading references. The implementation reuses existing kernel console and vfs paths for transport, avoiding new device drivers. Token counts remain under 200 per exchange to respect scheduler limits. The spec records only the minimal state needed for session tracking and discards buffers on shutdown. This approach favors a mid-tier remote model path over immediate local fallback to reduce repeated low-value calls.
