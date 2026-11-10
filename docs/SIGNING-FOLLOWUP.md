# Update signatures

The Conscious Intelligence Operating System (CIOS) authenticates an update package with Ed25519 over the whole AIUP header and payload.

`kernel/evolve.c` used to keep the 16-byte string `CIOS-SECRET-KEY!` in the image and accept a CRC-32 of that string plus only the first 2048 payload bytes. That check is gone. There is no private key in this repository.

What replaced it:

- `tools/cios-keygen` draws 32 bytes from `getrandom` and writes a 64-byte secret key and a 32-byte public key. The default paths are `build/keys/update.key` and `build/keys/update.pub`. `build/` is gitignored. Set `CIOS_UPDATE_KEY` and `CIOS_UPDATE_PUB` to use a key pair you already have.
- The x86_64 kernel build embeds that public key. `tools/mkupdate` signs with the matching secret key.
- `evolve_verify_signed` checks the CRC-32 of the entire payload and an Ed25519 signature over every byte of the header and payload. A trailer that is not the 72-byte `AISG` record is rejected. Secure mode still defaults to on.

Keep the secret key off the machine that only needs to verify, and do not commit it.
