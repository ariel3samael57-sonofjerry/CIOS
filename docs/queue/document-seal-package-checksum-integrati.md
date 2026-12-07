# Document Seal Package Checksum Integrati

<!-- drafted by the CIOS dev queue (job #2972, model tier large); merged on green CI, reported -->
## Document SEAL package checksum integration with journal hook

The SEAL package checksum integration adds a journal hook that records CRC32 values for every package before any claim or evolve step. The hook follows the existing logging contract already present in journal.c by appending a single line entry that contains the package identifier, computed checksum, and timestamp. This approach reuses the static line buffer and avoids new allocations.

Integration occurs only in paper or testnet environments. No mainnet activity, real wallets, keys, or live orders are permitted at any stage. The implementation selects cios-model first, then falls back through gemini, groq, openrouter, and local only when prior options are unavailable.

The change remains additive. It extends the journal without altering existing write paths or buffer sizes. Validation uses the same crc32 routine already present in update_sig.c. All operations stay within the documented load limits for the t3.micro guard. The resulting log entries enable later verification during batch_status checks without introducing extra runtime cost.
