# CIOS hook

ai-lang does not emit a CIOS journal yet. The line format and the tested helper are `contrib/seal/cios_journal.py`, described in [`../CONTRACTS.md`](../CONTRACTS.md).

The build manifest from `src/manifest.ts` stays a compiler artifact. It is not `var/log/cios.log` and it is not an `AIUP` update. A future runtime log should call the shared helper instead of growing a second text format. There is no agent-message stub beyond this note: 0.99.0 exposes a status string, not an envelope.
