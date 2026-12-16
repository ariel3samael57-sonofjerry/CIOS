# Document Interface Between Skynet Numeri

<!-- drafted by the CIOS dev queue (job #13617, model tier large); merged on green CI, reported -->
## Interface Between Skynet Numerics and SEAL Experiment Runner

This section records the paper-only integration path that connects Skynet numeric routines to the SEAL experiment runner. All work stays inside testnet or simulated environments. No mainnet activity, real wallets, keys, or live orders are permitted at any stage. The cios-model is invoked through the ordered fallback chain of gemini, then groq, then openrouter, then local execution. Real logic must reside in the target module; comment-only or scaffolding changes are rejected. Acceptance requires tests that fail before the update and pass after it, plus host gate and CI green status. Evidence consists of captured test output together with the exact diff that produced the result. The interface exposes fixed-point fitness calculations, regime filters, and walk-forward helpers from the numerics side to the runner side through defined entry points only. Changes follow additive drive rules and unified-diff format that applies cleanly. Every token and sentence must serve a direct purpose without repetition or padding.

<!-- drafted by the CIOS dev queue (job #14067, model tier large); merged on green CI, reported -->
## Interface Between Skynet Numerics and SEAL Logging

Skynet numerics reside in kernel/skynet_fp.c and kernel/evolve.c. The former supplies fixed-point equality checks such as skynet_fp_eq_f32. The latter implements fitness evaluation with fixed-point arithmetic that multiplies base fitness by a turnover penalty expressed in milli-units. These routines operate on paper data only and produce scalar results for regime and risk calculations.

SEAL logging is provided by kernel/journal.c through the function cios_journal_log. The routine accepts a constant character pointer and records messages without side effects on hardware state. Related entries appear in kernel/syscall_journal.c as a weak symbol for optional syscall-level capture.

The interface connects the two layers by routing numeric outputs from evolve fitness and skynet_fp checks into journal calls. Each numeric result is formatted as a plain string before being passed to cios_journal_log. No secrets, keys, or live trading paths are present. All operations remain confined to test vectors and paper backtests listed in the source tree.

This separation keeps numeric logic independent of logging format while ensuring every fitness or equality outcome can be recorded for later inspection. Changes to either side must preserve the existing function signatures and must be validated by the single recorded test_vectors success metric before any merge.
