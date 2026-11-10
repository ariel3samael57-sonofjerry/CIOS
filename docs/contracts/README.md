# Shared contracts — Conscious Intelligence Operating System (CIOS)

Starter notes for projects that talk to the Conscious Intelligence Operating System (CIOS) 0.99.0 tree. They describe the code that was imported. They do not freeze a future ABI, and they do not fill gaps with a guessed protocol.

| Topic | What 0.99.0 actually has |
|-------|--------------------------|
| [Userland ABI](userland-abi.md) | Syscall numbers, per-arch registers, ELF load window |
| [Signed update format](signed-update.md) | AIUP / AIPK bytes, payload CRC, Ed25519 trailer |
| [Agent message format](agent-message.md) | In-kernel status string only — no on-wire message |
| [Telemetry log format](telemetry-log.md) | Journal text file, plus in-memory rings and a weight blob |

The update package is authenticated with Ed25519 over the whole header and payload. The secret key is not stored in the repository. See [../SIGNING-FOLLOWUP.md](../SIGNING-FOLLOWUP.md).
