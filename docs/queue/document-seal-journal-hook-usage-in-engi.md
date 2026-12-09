# Document Seal Journal Hook Usage In Engi

<!-- drafted by the CIOS dev queue (job #4849, model tier large); merged on green CI, reported -->
## Document SEAL journal hook usage in engineering experiment logging

SEAL journal hooks record experiment steps during engineering runs on the CIOS kernel. The hook writes timestamped entries to the journal buffer in kernel/journal.c for later retrieval by simulation stepper tools. Each entry captures job outcome, kind classification, and milestone status without external dependencies.

Usage begins by calling the hook at the start and end of each test vector or paper backtest. The buffer holds up to JRN_MAX lines of fixed length, ensuring bounded memory use on freestanding builds. Hooks integrate with observe.c ring structures to sequence events across multiple runs.

This approach closes the reported gap in simulation stepper logging by providing consistent, replayable records. All operations remain limited to paper or testnet contexts. Fallback model chains process the resulting logs when primary paths are unavailable. Entries stay minimal and additive, supporting later analysis in evolve or fitness modules while preserving kernel stability across x86_64, aarch64, and riscv64 targets.
