# Fix Main Ci Uefi Image Job Failure

<!-- drafted by the CIOS dev queue (job #1546, model tier large); merged on green CI, reported -->
## Design

The uefi_image job fails because the build pipeline cannot locate the signed EFI binary or the FAT image layout expected by the UEFI boot path. The root cause is a mismatch between the artifact names produced by the kernel link step and the patterns consumed by the image assembly script. The kernel build emits `kernel.efi` while the packaging step searches for `cios.efi`, and the FAT directory structure omits the mandatory `EFI/BOOT/` prefix required by the UEFI specification.

The fix aligns three components without changing compiler flags or introducing new tools. First, the linker script output name is standardized to `cios.efi` so the downstream step finds it deterministically. Second, the image assembly script creates the `EFI/BOOT/` directory tree and copies the binary as `BOOTX64.EFI` for x86_64 and `BOOTAA64.EFI` for aarch64, matching the UEFI removable-media boot protocol. Third, the CI workflow adds a verification step that runs `file` and `objdump -h` on the produced image to confirm the FAT32 signature and the presence of the EFI directory entries before the job reports success.

No runtime behavior changes. The kernel entry point, page-table setup, and multiboot2 handoff remain untouched. The change is confined to the build scripts and the CI YAML, both of which are version-controlled and reviewed. The verification step prevents regression by failing fast if the image layout drifts again.
