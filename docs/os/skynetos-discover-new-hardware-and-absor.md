# Skynetos Discover New Hardware And Absor

<!-- drafted by the CIOS dev queue (job #16662, model tier mid); merged on green CI, reported -->
## Design for New Hardware Discovery and Borg Absorption

SkynetOS in CIOS version 0.99.0 detects attached devices through existing kernel modules that scan buses and report capabilities. The acpi.c module supplies power state queries while pci.c enumerates devices on the PCI bus and returns region details. cpu.c uses CPUID leaves to identify processor features on x86-64, aarch64, and riscv64 targets. virtio_blk.c, virtio_net.c, and nvme.c register block and network devices once their MMIO or PCI bars are validated. 

Borg absorption occurs when the evolve.c fitness evaluator scores a new driver against paper-only metrics such as fixed-point turnover and drawdown limits. Successful modules are recorded in the scheduler tables under milestone BORG. The process stays additive: discovered hardware descriptions are appended to existing call graphs without overwriting prior entries. All checks run inside the freestanding C11 environment and require green CI results before any merge. This keeps the kernel under the t3.micro load guard while allowing incremental extension of supported peripherals.
