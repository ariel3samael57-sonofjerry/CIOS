# CIOS hook

Reptilian does not emit a CIOS journal yet. The line format and the tested helper are `contrib/seal/cios_journal.py`, described in [`../../CONTRACTS.md`](../../CONTRACTS.md).

A CIOS log line is `TAG message\n` with tag `INF`, `WRN`, `ERR`, or `DBG`. Do not add a second formatter in this tree, and do not put journal records inside the `rept-wire` JSON frame. That frame is language RPC. CIOS 0.99.0 has no on-wire agent message; the readable agent value is the kernel status string. This note is the stub for those two contracts.
