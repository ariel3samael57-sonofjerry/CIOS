# CIOS hook

`contrib/ai-lang/cios_journal.py` emits CIOS journal lines by calling `contrib/seal/cios_journal.py`. The format is `TAG message\n` (`INF`, `WRN`, `ERR`, `DBG`), the same text `kernel/journal.c` writes. See [`../CONTRACTS.md`](../CONTRACTS.md).

`note_infer(fn, schema)` returns one info line. The build manifest from `src/manifest.ts` stays a compiler artifact. It is not `var/log/cios.log` and it is not an `AIUP` update. 0.99.0 exposes an agent status string, not an envelope.
