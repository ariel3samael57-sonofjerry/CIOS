# CIOS hook

`contrib/reptilian/cios_journal.py` emits CIOS journal lines by calling `contrib/seal/cios_journal.py`. The format is `TAG message\n` (`INF`, `WRN`, `ERR`, `DBG`), the same text `kernel/journal.c` writes. See [`../../CONTRACTS.md`](../../CONTRACTS.md).

`runtime_log(level, message)` returns one line. Do not put those records inside the `rept-wire` JSON frame. That frame is language RPC. CIOS 0.99.0 has no on-wire agent message; the readable agent value is the kernel status string.
