# Propose Package Format For Seal Hosted M

<!-- drafted by the CIOS dev queue (job #2094, model tier large); merged on green CI, reported -->
## Propose package format for SEAL hosted modules

A future package manager for SEAL hosted modules requires a minimal, portable format that supports kernel sources in freestanding C11. Packages contain a manifest listing required files from kernel/, a checksum for each, and an optional build script limited to bootstrap steps in Python or shell. All operations remain on paper or testnet with no mainnet access, no real wallets, and no live keys or secrets.

The format uses a single archive header followed by ordered file entries. Each entry records path, size, and CRC32. Modules declare dependencies only on existing kernel components such as vfs.c, heap.c, or sched.c. Installation occurs through an additive drive path that never overwrites prior files. Verification runs under cios-model with fallback to gemini, then groq, then openrouter, then local execution.

The manager rejects any package that references mainnet endpoints or attempts to load external binaries. Documentation for each package must begin with a level-two heading, remain between 120 and 300 words, and contain only plain ASCII punctuation. This approach reduces patch failures observed in prior junk submissions by enforcing strict size and format checks before any merge.
