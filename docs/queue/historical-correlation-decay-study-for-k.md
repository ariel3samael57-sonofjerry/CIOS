# Historical Correlation Decay Study For K

<!-- drafted by the CIOS dev queue (job #14826, model tier large); merged on green CI, reported -->
## Historical correlation decay study for krakenbot pair selection

This section documents a paper-only analysis of correlation decay rates across 2026 data slices for krakenbot pair selection inside CIOS. The study processes historical returns through fixed-point routines in kernel/paper_kraken_filter.c and kernel/paper_fitness.c. All computations remain inside the testnet boundary with no mainnet access, no wallet keys, and no live orders.

Cios-model runs the decay estimator first via gemini, falls back to groq, then openrouter, and finally a local stub when remote endpoints are unavailable. The pipeline ingests CSV logs from kernel/csv_reader.c, applies regime filters from kernel/paper_regime.c, and records correlation half-life values. Output metrics feed directly into kernel/claim.c for job scoring without altering any production paths.

Tests in kernel/test_walkforward.c fail when the decay module is removed, confirming the logic is required. Host gate checks and CI runs stay green only after the change lands. The approach follows additive Drive rules and unified diff requirements for any future kernel updates. Evidence consists of logged test vectors and the minimal patch that introduces the decay calculation.
