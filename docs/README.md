# Docs — Conscious Intelligence Operating System (CIOS)

These notes live with the canonical Conscious Intelligence Operating System (CIOS) source. Release images stay on Google Drive. Changes to behavior belong in this repository.

## Starter contracts (0.99.0)

Shared surfaces other projects can build against. Each one is taken from the imported tree. Anything the source does not say is marked unknown.

| Contract | File |
|----------|------|
| Userland ABI | [contracts/userland-abi.md](contracts/userland-abi.md) |
| Signed update format | [contracts/signed-update.md](contracts/signed-update.md) |
| Agent message format | [contracts/agent-message.md](contracts/agent-message.md) |
| Telemetry log format | [contracts/telemetry-log.md](contracts/telemetry-log.md) |

[SIGNING-FOLLOWUP.md](SIGNING-FOLLOWUP.md) describes the Ed25519 update signature. The secret key is not part of this tree.

[DEPLOY.md](DEPLOY.md) is how to build the x86_64 UEFI disk image, boot it under QEMU, and write it to USB. EC2 import is still a note, not a finished path.

SEAL, Reptilian, and ai-lang snapshots that should target these contracts are listed in [`../contrib/README.md`](../contrib/README.md).

## Notes shipped in the 0.99.0 tree

These files were already in the imported source. Several still use an older version or phase number than `VERSION` (`0.99.0`).

- [ARCHITECTURE.md](ARCHITECTURE.md)
- [DESIGN.md](DESIGN.md)
- [EVOLUTION.md](EVOLUTION.md)
- [AI_EVOLUTION.md](AI_EVOLUTION.md)
- [ROADMAP.md](ROADMAP.md)
- [ROADMAP-PRODUCTION.md](ROADMAP-PRODUCTION.md)
- [INSTALL.md](INSTALL.md)
- [ACCESSIBILITY.md](ACCESSIBILITY.md)
