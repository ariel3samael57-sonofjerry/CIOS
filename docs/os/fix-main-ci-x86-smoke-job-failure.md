# Fix Main Ci X86 Smoke Job Failure

<!-- drafted by the CIOS dev queue (job #1549, model tier large); merged on green CI, reported -->
## Design

The x86_smoke job fails because the kernel does not reach the shell prompt within the CI timeout. The boot path on x86_64 uses Multiboot2 entry, early page tables from fb.c, VGA console, and the portable shell in shell_port.c. The failure indicates a hang before user interaction, likely in PCI enumeration, interrupt setup, or the scheduler idle loop.

The fix proceeds in three stages. First, add a minimal boot progress log to the VGA console at each major init milestone: GDT, IDT, lapic, pci, virtio, net, and shell start. Each log line uses console_write from console.c and includes a static tag so the CI log can be grepped for the last reached milestone. Second, harden the PCI and virtio initialization paths in pci.c, virtio_blk_pci.c, and virtio_net_pci.c to return error codes instead of spinning on device readiness. The shell_port.c entry point must handle missing block or net devices gracefully and still present a prompt. Third, adjust the CI job to capture the serial output and fail explicitly if the shell prompt tag is absent after thirty seconds.

No test is weakened. The existing smoke test remains the gate; the kernel changes make the failure mode observable. The patch touches only kernel/ sources and the CI workflow file. All changes are freestanding C11 and compile on the t3.micro runner.
