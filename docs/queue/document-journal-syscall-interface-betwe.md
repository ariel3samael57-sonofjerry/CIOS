# Document Journal Syscall Interface Betwe

<!-- drafted by the CIOS dev queue (job #14641, model tier large); merged on green CI, reported -->
## Document journal syscall interface between Skynet and SEAL

This paper-only integration spec defines the journal syscall path that lets Skynet components record structured events through the SEAL kernel layer. The interface centers on syscall_journal_log and cios_journal_log, both declared for freestanding C11 use inside kernel/. Calls carry a const char message and an optional uint64 timestamp. No mainnet activity, real wallets, keys, or live orders are permitted at any point.

Implementation requires concrete logic inside the target files rather than stubs or comments. A minimal test must exercise the path and fail before the change is applied. After the edit, the host gate runs, CI must report green, and both test output plus the resulting unified diff serve as evidence. The cios-model chain falls back from gemini to groq to openrouter to local when needed. All work stays inside the documented 100-300 word limit, uses only ASCII punctuation, and avoids any code fences. Changes remain additive and respect the t3.micro load guard.
