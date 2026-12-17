# Lang Draft Minimal Lsp Completion Spec F

<!-- drafted by the CIOS dev queue (job #4770, model tier large); merged on green CI, reported -->
## LANG: Draft minimal LSP completion spec for AI lang

This section defines a minimal language server protocol completion specification for AI lang use inside CIOS. Work stays limited to paper and testnet settings to avoid any mainnet exposure or live execution paths. The design supports later toolchain steps while remaining additive and safe. Completion requests route through cios-model with an ordered fallback of gemini then groq then openrouter then local. Suggestions draw from existing kernel symbols in files such as kernel/shell.c, kernel/cc.c, kernel/vfs.c and kernel/proc.c. The spec keeps output short, uses only plain text responses, and omits any secret or key material. It records each completion outcome for later review against the logged job metrics. Future patches must apply cleanly through git apply and respect the t3.micro load guard. This draft therefore provides a narrow, testable base for incremental refinement without introducing defects or redundant tokens.
