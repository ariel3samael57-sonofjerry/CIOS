# Signed update format — Conscious Intelligence Operating System (CIOS)

Status: byte layout used by the Conscious Intelligence Operating System (CIOS) **0.99.0** tree (`kernel/include/evolve.h`, `kernel/evolve.c`, `tools/mkupdate.c`). The trailer check is not a cryptographic signature. Replacing it is [../SIGNING-FOLLOWUP.md](../SIGNING-FOLLOWUP.md). This document does not change accept/reject behavior.

## AIUP package

On disk and in the VFS, a package is a header plus a payload. The header is `struct aiup_header` with `__attribute__((packed))` (44 bytes):

| Offset | Size | Field | Meaning |
|--------|------|-------|---------|
| 0 | 4 | `magic` | `0x50554941` (`AIUP` as a little-endian `uint32`, bytes `41 49 55 50`) |
| 4 | 32 | `version` | ASCII, NUL-padded. `mkupdate` keeps a NUL inside the field (31 characters max). |
| 36 | 4 | `crc32` | CRC-32 of the payload only |
| 40 | 4 | `size` | Payload length in bytes |
| 44 | `size` | payload | Opaque bytes, or an AIPK archive |

`evolve_verify` rejects a bad magic, a `size` that extends past the buffer, or a CRC mismatch. Extra bytes after the payload are allowed by that check. The CRC covers `size` bytes and does not cover the header.

CRC-32 is the IEEE algorithm implemented in both `evolve_crc32` and `tools/mkupdate.c`: init `0xFFFFFFFF`, polynomial `0xEDB88320`, reflected, final bitwise NOT. `mkupdate` writes `magic`, `crc32`, and `size` with host `memcpy` of `uint32_t`. The kernel compares those fields as native `uint32_t`. The arches this tree builds are little-endian. A big-endian host tool is not specified.

`tools/mkupdate.c` usage, unchanged:

```text
mkupdate <out.pkg> <version> <payload-file>
mkupdate <out.pkg> <version> -pack name=file [name=file ...]
```

The single-file form stores the file bytes as the payload. The `-pack` form builds an AIPK payload (below). `mkupdate` does not append a MAC trailer.

## AIPK payload

Optional archive inside the AIUP payload. `aipk_extract` reads every multi-byte integer as explicit little-endian:

| Offset | Size | Field |
|--------|------|-------|
| 0 | 4 | magic `0x4B504941` (`AIPK`, bytes `41 49 50 4B`) |
| 4 | 4 | file count |
| 8 | repeated | `name_len` u16, `name` (`name_len` bytes, no required NUL), `data_len` u32, `data` |

A payload whose first four bytes are not `AIPK` is left opaque. Extraction returns success and does not unpack it. Names are copied into a 64-byte buffer (63 characters plus NUL) for the VFS write; the cursor still advances by the full `name_len`. `mkupdate -pack` caps each input file at 32768 bytes and the whole AIPK buffer at 65536 bytes. Those are tool limits, not fields in the format.

`evolve_install` checks the AIUP CRC, extracts AIPK into the VFS, then calls `evolve_stage`.

## MAC trailer (current check, not a signature)

`evolve_verify_signed`:

1. Runs `evolve_verify` on the AIUP header and full-payload CRC.
2. Requires `len >= sizeof(header) + size + 4`.
3. Reads the four bytes immediately after the payload as a little-endian `uint32`.
4. Compares them to `evolve_mac(payload, size)`.

`evolve_mac` copies the key and then at most 2048 payload bytes into a stack buffer and returns `crc32(key || that prefix)`. The default key is the 16 bytes `CIOS-SECRET-KEY!`, compiled into `evolve.c`. `evolve_set_key` replaces up to 16 bytes. Secure mode defaults to on (`evolve_set_secure`).

Where that check runs:

- x86_64 `evolve_stage`, when secure mode is on, requires `CAP_EVOLVE` or `CAP_ADMIN`, then `evolve_verify_signed`. A package produced by `mkupdate` has no trailer, so this stage fails.
- x86_64 with secure mode off uses `evolve_verify` only (full-payload CRC).
- Other arches compile out that block. `evolve_stage` uses `evolve_verify` only.
- `evolve_install` itself calls `evolve_verify`, then `evolve_stage`, so the x86_64 secure path still applies at stage time.
- `evolve_fetch_auto` checks `evolve_verify` on a TFTP payload before `evolve_stage`.

No algorithm id, key id, or signature length is stored in the header. The trailer is only those four CRC bytes.

## Slots and fetch

Package slots and markers (`evolve.h`):

| VFS name | Role |
|----------|------|
| `slot_a.pkg` / `slot_b.pkg` | Staged AIUP blobs |
| `slot_active` | One letter, `A` or `B`, plus a newline |
| `slot_pending` | Inactive slot waiting for commit |
| `boot/slot_a.img` / `boot/slot_b.img` | Same bytes also stored as a boot image |
| `boot/active_slot` | Copy of the active letter |
| `boot/active` / `boot/pending` | Boot-image slot letters |

`evolve_stage` writes the inactive slot and sets pending. `evolve_commit` flips the active marker. It does not re-check the CRC. Rollback requires a package in the other slot.

In-kernel readers use fixed buffers, separate from the format: `evolve_apply_path`, slot load, and UDP fetch use 8192 bytes; `evolve_install_path` uses 24576 bytes.

UDP fetch sends the 14 bytes `CIOS-EVOLVE-GET` from local port 40000. `tools/evolve-send.py` accepts a datagram only if it contains the bytes `AIOS-EVOLVE`. Those strings do not match. The script's default port is 9999. `evolve_fetch_auto` does not use that UDP path. It TFTP-gets `update.pkg` from 10.0.2.2 (QEMU user-net host) and, on failure, applies VFS path `update.pkg`.

## Not specified in 0.99.0

- A maximum package size in the format. Only the fixed reader buffers above are visible.
- Whether a 32-byte version with no NUL must be accepted. The in-tree producer writes a NUL. `evolve_report` prints the field as a C string.
- A key distribution, key id, or algorithm field. See the follow-up note. Do not add one by inventing a header.
- Chunking for UDP. The Python tool refuses payloads larger than 60000 bytes and otherwise sends one datagram. The kernel does not document a chunk header.
- Agreement between `CIOS-EVOLVE-GET` and `AIOS-EVOLVE`. Both strings are in the tree; they do not match.
- TFTP option negotiation beyond `tftp_get` of a single filename.
