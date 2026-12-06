# CIOS Kernel: Multi-objective Evolve Weighting Addition
# Conscious Intelligence Operating System (CIOS)

All agents, bots, workers, and dispatchers must follow [POLICY.md](/root/cios/POLICY.md) (board copy: `collab/POLICY.md`).

Canonical source for the Conscious Intelligence Operating System (CIOS) — a freestanding multi-arch kernel and userland, with signed updates, agent messaging, and telemetry as the hub other projects (SEAL, Reptilian, ai-lang, admin tools) should build against.

The imported tree is **0.99.0**. See `VERSION` and `RELEASE.txt`. Google Drive is for release artifacts only: install images, packaged drops, and checksums. Do not treat a Drive zip as the place to edit the system. Later work — kernel, userland, boot, tools, tests, and contracts — should land in this repository.

## Layout

The imported 0.99.0 tree keeps the project layout from that release:

| Path | Role |
|------|------|
| `Makefile` | x86_64, aarch64, and riscv64 builds |
| `kernel/` | Shared kernel, including the x86-heavy subsystems |
| `arch/` | Architecture code (aarch64, riscv64, x86_64 HAL) |
| `boot/` | x86_64 Multiboot2 entry |
| `userland/` | Userspace programs and the x86_64 syscall helpers |
| `tools/` | Host tools as source (`mkupdate.c`, `mkfs.aifs.c`, Python helpers) |
| `tests/` | Smoke and static checks |
| `docs/` | Design notes and the starter contracts below |
| `.github/` | CI workflow shipped with 0.99.0 |

Host binaries that sat next to their sources in the Drive drop are not stored here. `make` builds `tools/mkupdate` and `tools/mkfs.aifs` from the `.c` files. Generated `kernel/*_blob.c` files are checked-in sources the kernel build compiles in.

## Build and run

x86_64 (serial console, then framebuffer):

```bash
sudo apt install build-essential nasm grub-pc-bin grub-common xorriso qemu-system-x86 mtools
make x86_64
make run
make run-gui
```

Other targets already in the Makefile: `make aarch64`, `make riscv64`, `make test`, `make release`.

`make image` writes a UEFI GPT disk and a hybrid ISO. See [docs/DEPLOY.md](docs/DEPLOY.md).

## Contracts for other projects

Other projects should build against the starter notes in [`docs/contracts/`](docs/contracts/README.md). They record the userland ABI, the Ed25519 update package, the in-kernel agent status, and telemetry. Gaps are marked as unknown.

- [Userland ABI](docs/contracts/userland-abi.md)
- [Signed update format](docs/contracts/signed-update.md)
- [Agent message format](docs/contracts/agent-message.md)
- [Telemetry log format](docs/contracts/telemetry-log.md)

Update packages are signed with Ed25519 over the whole package. The secret key stays outside this repository. See [docs/SIGNING-FOLLOWUP.md](docs/SIGNING-FOLLOWUP.md).

SEAL, Reptilian, and ai-lang snapshots live under [`contrib/`](contrib/README.md). They stay outside the kernel build and should target the contracts above.

Older design notes (`docs/ARCHITECTURE.md`, `docs/ROADMAP.md`, and the rest) came with the 0.99.0 tree. Some of them still describe earlier phase numbers. `VERSION` is the release identity for this import.

## License

MIT. See `LICENSE`.
