# Update signing follow-up

The Conscious Intelligence Operating System (CIOS) update path in `kernel/evolve.c` does not sign packages.

What the 0.99.0 source does instead:

- The key is a 16-byte array compiled into `evolve.c` (`CIOS-SECRET-KEY!`). `evolve_set_key` can replace it at runtime, up to 16 bytes. Nothing loads a key from outside the kernel image.
- `evolve_mac` computes CRC-32 (IEEE, polynomial `0xEDB88320`) over `key || payload`, and it stops after the first 2048 payload bytes.
- On x86_64, with secure mode left at its default (on), `evolve_stage` requires a 4-byte little-endian trailer equal to that value. `tools/mkupdate.c` does not write the trailer.

A later change should replace this check. Do not build new tooling that depends on the hardcoded key or the 2 KB CRC. This note does not change `evolve.c`, `mkupdate.c`, or the accept/reject behavior.
