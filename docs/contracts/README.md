# Shared contracts — Conscious Intelligence Operating System (CIOS)

Starter notes for projects that talk to the Conscious Intelligence Operating System (CIOS) 0.99.0 tree. They describe the code that was imported. They do not freeze a future ABI, and they do not fill gaps with a guessed protocol.

| Topic | What 0.99.0 actually has |
|-------|--------------------------|
| [Userland ABI](userland-abi.md) | Syscall numbers, per-arch registers, ELF load window |
| [Signed update format](signed-update.md) | AIUP / AIPK bytes, CRC, and the current MAC trailer |
| [Agent message format](agent-message.md) | In-kernel status string only — no on-wire message |
| [Telemetry log format](telemetry-log.md) | Journal text file, plus in-memory rings and a weight blob |

The update MAC is recorded so callers can see what the kernel checks today. Replacing it is tracked in [../SIGNING-FOLLOWUP.md](../SIGNING-FOLLOWUP.md).
