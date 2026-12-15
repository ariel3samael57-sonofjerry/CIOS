# Document Minimal Testnet Verification Fl

<!-- drafted by the CIOS dev queue (job #12645, model tier large); merged on green CI, reported -->
## Minimal Testnet Verification Flow for AI Lang Contracts

The minimal testnet verification flow confirms AI lang contracts operate correctly under paper conditions only. It begins with cios-model invocation using the ordered fallback chain of gemini, groq, openrouter, and local execution. Each step runs inside the kernel test harness without external network calls beyond the declared testnet endpoints.

Verification requires real logic changes in the target file. Stubs, comments, or scaffolding produce immediate rejection. Tests must demonstrate failure before the change and pass after it. The host gate executes first, followed by full CI runs that remain green on all arches.

Evidence consists of captured test output logs plus the exact unified diff that produced the result. All activity stays within documented paper boundaries. No mainnet addresses, live orders, or credential material enter the process at any point. The flow records outcomes in the journal for later review and enforces the 100-450 word limit on resulting documents.
