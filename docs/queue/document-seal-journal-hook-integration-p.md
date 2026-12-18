# Document Seal Journal Hook Integration P

<!-- drafted by the CIOS dev queue (job #15832, model tier large); merged on green CI, reported -->
## SEAL Journal Hook Integration Points for Engineering Apps

The CIOS kernel exposes journal hooks via cios_journal_log in kernel/journal.c and the weak syscall_journal_log entry in syscall_journal.c. Engineering apps register at these points from service.c, policy.c, and evolve.c to record fitness, risk, and regime events. SEAL layers attach during boot through kernel.c initialization so that paper fitness calculations in paper_fitness.c and paper_kraken.c emit structured entries. All paths stay inside testnet and paper boundaries with no mainnet references or credential handling. Model selection follows the documented fallback order of cios-model then gemini, groq, openrouter, and local. Integration requires actual call sites that produce observable log output; tests in test_vectors exercise the hooks and fail when the registration is absent. Host gate checks plus green CI runs supply the required evidence before any merge.
