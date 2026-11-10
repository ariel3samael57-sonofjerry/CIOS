# Installation — Conscious Intelligence Operating System (CIOS)

This note shipped with the Conscious Intelligence Operating System (CIOS) source. It describes an earlier install flow than the imported `VERSION` (`0.99.0`).

## Quick start (QEMU)

```bash
make x86_64
qemu-system-x86_64 -cdrom build/x86_64/aios.iso \
  -m 256 -serial stdio -display none
```

With GUI (ramfb):

```bash
make run-gui
# or:
qemu-system-x86_64 -cdrom build/x86_64/aios.iso -m 256 \
  -device ramfb -display gtk -serial stdio
```

## Install to virtio disk (AIFS)

1. Boot the ISO with a virtio-blk disk attached.
2. At the shell:

```text
install
```

This will:
- format/mount AIFS if needed
- write `boot/active_slot` = A
- flush journal + mark clean recovery
- sync learn weights

3. Reboot from disk (or keep using ISO with disk for persistence).

## Accessibility

```text
a11y              — show status
a11y on           — high-contrast palette + larger UI hints
a11y off          — default Tokyo Night palette
```

In the desktop Control window, contrast follows kernel a11y flag after restart of GUI.

## Security defaults (Phase Y)

- Secure evolve **on** — packages need MAC trailer + CAP_EVOLVE
- Policy enforce **on**
- Init runs as **uid 0** with full capabilities

## Smoke CI

```bash
./tests/ci-matrix.sh
```
