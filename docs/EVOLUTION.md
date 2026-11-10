# Self-evolution model — Conscious Intelligence Operating System (CIOS)

This note shipped with the Conscious Intelligence Operating System (CIOS) source.

```
observe → propose → patch → build → test → release → observe
```

## Phase E (0.22) — in-tree tooling

| Piece | Role |
|-------|------|
| **AIUP package** | `magic \| version[32] \| crc32 \| size \| payload` |
| **`tools/mkupdate`** | Host builder for `.pkg` files |
| **`tools/evolve-send.py`** | UDP server for fetch experiments |
| **A/B slots** | `slot_a.pkg` / `slot_b.pkg` + `slot_active` marker |
| **Shell** | `evolve status\|apply\|commit\|rollback\|fetch` |
| **CRC-32** | IEEE check of the whole payload; not the authenticator |
| **Ed25519 trailer** | Signature over the header and payload. See [contracts/signed-update.md](contracts/signed-update.md) |
| **CI** | `.github/workflows/build.yml` — build, smoke, SHA256 |

### Operator flow

```bash
# Host: build a package from a payload file
./tools/mkupdate update.pkg 0.22.1 notes.txt

# Embed into disk image (optional)
./tools/mkfs.aifs disk.img 4 update.pkg=update.pkg

# Guest shell:
evolve status
evolve apply update.pkg   # stage into inactive slot
evolve commit             # flip active
evolve rollback           # return to previous slot
evolve fetch              # UDP pull from 10.0.2.2:9999 (best-effort)
```

### Safety

- Verify CRC before stage
- Never auto-commit without explicit `evolve commit`
- QEMU first; no silent bare-metal flash
- Rollback requires a valid package in the alternate slot

## Cadence

| Cadence | Action |
|---------|--------|
| Every change | `make test` (x86 smoke) |
| Milestone | Bump VERSION, ROADMAP, RELEASE.txt |
| CI | GitHub Actions: ISO + SHA256SUMS + demo.pkg |
