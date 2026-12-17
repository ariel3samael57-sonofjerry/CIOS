# Document Journal Syscall Contract For Re

<!-- drafted by the CIOS dev queue (job #15251, model tier large); merged on green CI, reported -->
## Journal Syscall Contract for Recon Integration

The journal syscall contract defines a minimal logging path for kernel events during Recon design slices. It operates only in paper and testnet settings. The interface centers on syscall_journal_log declared as a weak symbol in syscall_journal.c that routes through cios_journal_log in journal.c. Recon components call this path to record timestamps and messages without altering core scheduler or memory flows. Processing occurs via cios-model under the ordered fallback of gemini then groq then openrouter then local. All activity stays additive and confined to simulated data. Acceptance requires functional logic inside the target files rather than placeholders. Tests must fail before the update and pass after it. Host gate verification plus full CI must both complete with green results. Evidence takes the form of captured test output together with the exact diff that produced the change. The contract avoids any external network or persistent state outside the allowed test boundaries.
