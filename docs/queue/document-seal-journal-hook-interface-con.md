# Document Seal Journal Hook Interface Con

<!-- drafted by the CIOS dev queue (job #7935, model tier large); merged on green CI, reported -->
## Document SEAL journal hook interface contract

The SEAL journal hook interface provides a weak symbol entry point for logging kernel events through syscall_journal_log. This contract integrates with cios_journal_log in the journal subsystem and supports language model fallback chains using cios-model first, then gemini, groq, openrouter, and local execution. All operations remain restricted to paper or testnet contexts with no mainnet activity permitted. Real implementation logic must reside in the target file rather than stubs or comments. Tests are required to fail in the absence of the change, and both host gate verification plus CI must reach green status before acceptance. Evidence consists of passing test output paired with the exact unified diff that introduced the logic. The interface draws from existing syscall and journal sources to ensure additive changes only. Word count and format constraints enforce concise factual description without redundant elements.
