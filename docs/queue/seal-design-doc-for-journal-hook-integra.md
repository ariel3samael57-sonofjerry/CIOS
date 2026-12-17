# Seal Design Doc For Journal Hook Integra

<!-- drafted by the CIOS dev queue (job #5264, model tier large); merged on green CI, reported -->
## SEAL: Design doc for journal hook integration points

SEAL requires journal hooks to log fixed-point fitness values and regime detections during paper research runs. Integration begins at the entry points in journal.c for cios_journal_log calls and extends to syscall_journal.c for weak syscall_journal_log symbols. These points allow cios-model to record walkforward results and diversity penalties without altering core scheduler paths.

Fallback chain uses gemini first, then groq, openrouter, and local only on testnet. Hooks attach after paper_fitness and evolve_mut evaluations to capture turnover metrics in milli-units. All writes remain additive in the journal ring and respect the t3.micro load guard by limiting ring size to observed event counts.

No mainnet activity occurs. Hooks stay confined to paper_backtest and batch_walkforward flows. Validation occurs via supply_verify and doc_target_validate before any merge. This keeps output minimal while ensuring every token in the log earns its place through direct correlation to fitness scores.
