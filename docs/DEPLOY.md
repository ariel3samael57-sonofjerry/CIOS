## Update and Rollback Flow – Signed Repository Index and Upgrade

The CIOS kernel is updated using a signed repository index that guarantees the integrity and authenticity of every release. When a new version is published, the build system creates a SHA‑256 hash for each file in the source tree and signs the complete list with the project’s private key. The resulting `repo.idx` file contains file paths, their digests, and a signature block. The bootloader validates this signature before copying any files to the target system; a mismatch aborts the update and triggers a safe‑boot fallback.

The upgrade proceeds in three atomic stages:

1. **Verification** – The update routine loads `repo.idx`, checks the signature, and verifies each listed file against its on‑disk hash. The process continues only if every entry matches.
2. **Staging** – Verified files are written to a temporary overlay partition, preserving the current root filesystem while the new kernel and modules are staged.
3. **Activation** – The bootloader swaps the overlay to become the primary root and records the new index version. If the system boots successfully and passes health checks, the overlay is committed; otherwise the bootloader reverts to the previous root and restores the prior `repo.idx`.

Rollback is deterministic: a failed health check causes the bootloader to discard the staged overlay and reload the last known‑good signed index, ensuring that only fully verified code is ever executed.
# Deploying CIOS 0.99.0 on x86_64

`make image` builds two artifacts from the existing Multiboot2 kernel (`build/x86_64/aios-kernel.elf`):

| File | What it is |
|------|------------|
| `build/x86_64/cios.img` | Raw GPT disk. An EFI System Partition holds Limine and the kernel. A small BIOS boot partition holds Limine's legacy stage 2, so the same image boots UEFI and BIOS. |
| `build/x86_64/cios.iso` | Hybrid ISO (El Torito BIOS and UEFI) of the same kernel. |

The image is aimed at a later AWS EC2 Nitro import: a raw disk, UEFI boot, and the kernel console on COM1. It does not boot on Nitro yet. The gaps are listed at the end.

Limine **12.9.6** (BSD-2-Clause, Copyright (C) 2019-2026 Mintsuki, 2026 Kamila Szewczyk, and contributors) is fetched at build time from the URL and checksum in `third_party/limine/pin.env`. The tarball lands in `build/limine/`, which is gitignored. The host `limine` installer is compiled from the `limine.c` in that tarball. No signing key is read or written. `build/keys/` stays gitignored.

## Build

Host packages (Debian/Ubuntu):

```bash
sudo apt install build-essential nasm mtools xorriso qemu-system-x86 ovmf curl fdisk
```

`sfdisk` comes from the `fdisk` package.

```bash
make image
```

That is `tools/mkimage`. It builds the x86_64 kernel if `make` has not already, downloads Limine when the checksum is missing, and writes both files. `sha256sum` of the two outputs is printed.

The layout of `cios.img` is fixed:

- 512-byte sectors, 1 MiB aligned, 51 MiB total
- protective MBR plus Limine BIOS stage 1
- GPT disk GUID `C1050000-0099-4000-8000-000000000001`
- partition 1, BIOS boot, 1 MiB, type `21686148-6449-6E6F-744E-656564454649`
- partition 2, ESP, 48 MiB FAT32, type `C12A7328-F81F-11D2-BA4B-00A0C93EC93B`, label `CIOS`, serial `C1050099`

The ESP uses 512-byte clusters so the volume has more than 65525 clusters. EDK2 (OVMF, and the Nitro firmware) will not mount a smaller FAT32; it expects FAT16 below that line. The fixed disk stays FAT32, which is what the UEFI system partition on a non-removable disk is specified to be.

On the ESP:

- `EFI/BOOT/BOOTX64.EFI` — Limine, the default UEFI path
- `EFI/BOOT/limine.conf` and `boot/limine.conf`
- `boot/limine-bios.sys`
- `boot/aios-kernel.elf`
- `VERSION`

`boot/limine.conf` boots that ELF with `protocol: multiboot2` and `cios.gui=0`, so the kernel stays on the serial console instead of the framebuffer desktop. `timeout: 0` skips the menu. Limine and the kernel both use COM1.

The ELF is linked at 64 MiB (`boot/linker.ld`). The image's BSS makes the load about 9.5 MiB long, and a QEMU/OVMF map has an ACPI NVS hole at 8 MiB. Limine will not place a multiboot2 kernel across that hole. 32 MiB is `USER_BASE`, the window `exec` copies user programs into, so the kernel sits above that window. GRUB loads the same ELF.

A second `make image` on the same machine produces the same bytes. The script forces `SOURCE_DATE_EPOCH=1700000000` (2023-11-14 22:13:20 UTC), fixed GPT ids, and a fixed FAT serial. `tools/fat-epoch.py` rewrites FAT directory timestamps to that epoch because mtools otherwise stores the clock. The kernel ELF itself still depends on the host compiler; two different gcc versions will not match.

## Boot in QEMU

OVMF (the `ovmf` package) is the firmware. The script copies a fresh VARS file so the system firmware store is not modified.

```bash
./tools/boot-uefi.sh
```

Serial is stdio. Ctrl-C stops QEMU. The firmware is a `pc` machine with the disk on IDE, which OVMF reads without a virtio driver. There is no NIC (`-nic none`). The kernel then reports that virtio-blk and virtio-net are absent; that is the headless disk image, not a failure.

The boot banner and the journal line are:

```text
CIOS 0.99.0
=====================
Multiboot2: OK
INF multiboot2 ok
```

`INF multiboot2 ok` is the same `TAG message` line `journal_flush` stores in `var/log/cios.log` (`INF`, `WRN`, `ERR`, `DBG`). Later boot lines use that form too. See `contrib/CONTRACTS.md`.

The CI check is the same boot with a timeout:

```bash
./tools/boot-uefi.sh --check
```

It waits until `CIOS 0.99.0`, the banner rule, `INF multiboot2 ok`, and `Init complete.` have appeared on COM1, then stops QEMU. The serial log is `build/x86_64/uefi-serial.log`.

The hybrid ISO under the default SeaBIOS firmware:

```bash
qemu-system-x86_64 -m 256M -cdrom build/x86_64/cios.iso \
  -serial stdio -display none -no-reboot -nic none
```

UEFI CD boot uses the same OVMF pair as the raw disk, with `-cdrom` instead of the IDE disk. `tools/boot-uefi.sh` itself always boots `cios.img`.

## Write to USB

The raw image is a whole disk. On a UEFI machine the firmware loads `\EFI\BOOT\BOOTX64.EFI` from the ESP. On a BIOS machine Limine's MBR stage runs.

Identify the stick first (`lsblk`). The command below erases that device.

```bash
sudo dd if=build/x86_64/cios.img of=/dev/sdX bs=4M conv=fsync status=progress
```

Do not point `of=` at the system disk. The image is 51 MiB; it does not fill a large stick, and the stick's old partition table is gone.

`cios.iso` can be written the same way. Optical media can also be burned as a normal ISO.

## EC2 (not done)

The disk is shaped for a later Nitro import. Nothing in this tree has been imported or booted on EC2.

Intended path, once a bucket and credentials exist:

```bash
aws s3 cp build/x86_64/cios.img s3://BUCKET/cios-0.99.0.img
aws ec2 import-snapshot \
  --description "CIOS 0.99.0 x86_64" \
  --disk-container "Format=RAW,UserBucket={S3Bucket=BUCKET,S3Key=cios-0.99.0.img}"
```

When the import task reports `completed`, register an HVM AMI with `--boot-mode uefi` and the snapshot as the root volume (`gp3` is enough). Enable the account's EC2 serial console and read it with `aws ec2 get-console-output`. The kernel already writes COM1 (`0x3F8`), which is that console.

Still required before a Nitro instance is useful:

- **NVMe root volume.** `kernel/nvme.c` is a polled PCIe NVMe driver (admin queue, one I/O queue, 512-byte logical blocks) wired in front of virtio-blk. `tests/nvme-disk.sh` boots `cios.img` under OVMF with `-device nvme` and checks that diskfs mounts that disk. A Nitro import has not been run, so the driver is verified on QEMU's NVMe device, not on Amazon's controller.
- **ENA.** `kernel/ena.c` programs the admin queue, reads device attributes (MAC and MTU), and keeps one TX queue and one RX queue. `net_init` uses it when the Amazon PCI function is present and otherwise keeps virtio-net. QEMU has no ENA device, so that MMIO path is not booted here. What CI does run is `tests/ena-desc.sh`: admin GET_FEATURE and CREATE_SQ/CREATE_CQ bytes, TX/RX descriptor fields, phase wrap on a queue, and completion parsing including the MAC in a device-attributes response. Still needs a real Nitro instance: reset and admin round-trip, the doorbells the device returns, and a packet that actually leaves the host.
- **Import and boot have not been run.** `import-snapshot` can still reject the image (size, GPT layout, or bucket permissions). The register-image boot mode must be `uefi`; a legacy-BIOS AMI will not use the ESP.
- **Secure Boot is off.** `BOOTX64.EFI` is the unsigned Limine binary. Do not enroll Secure Boot on the AMI.
- **No cloud-init, NVMe EBS names, or instance metadata.** The serial banner is the only thing this image is set up to show on first boot.
