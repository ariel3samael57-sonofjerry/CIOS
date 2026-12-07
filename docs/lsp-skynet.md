## LSP Extension for Skynet Bytecode Symbols

This adds symbol support for Skynet bytecode in the LSP server.
Symbols cover functions, labels, and constants from bytecode sections.
Use standard LSP requests for hover, definition, and references.
Fallback chain remains gemini then groq then openrouter then local.
No mainnet, no keys, no live execution. Paper and testnet only.
Implementation stays in one small C11 module for freestanding targets.
Test vectors confirm basic symbol extraction on sample bytecode.
