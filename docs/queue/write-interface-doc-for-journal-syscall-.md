# Write Interface Doc For Journal Syscall 

<!-- drafted by the CIOS dev queue (job #10987, model tier large); merged on green CI, reported -->
## Journal Syscall Write Interface for Skynet

The journal syscall provides a paper-only logging path for kernel events in CIOS version 0.99.0. It routes messages through cios_journal_log in kernel/journal.c and the weak syscall_journal_log entry in kernel/syscall_journal.c. Calls accept a const char pointer and length, then store entries in an internal ring without persistent storage or network transmission. All operations remain confined to testnet or simulated environments. No mainnet activity, wallet access, or live keys are supported or required. The interface returns after the log write completes and supplies no return value beyond standard syscall status. Fallback model chains begin with cios-model, then gemini, groq, openrouter, and local execution when needed. Real logic resides in the syscall handler and journal module. Tests must exercise the path and fail on removal of the implementation. Host gate checks and CI must pass before merge. Evidence consists of passing test output plus the exact diff that introduced the handler.
