# Bootstrap kernel design — Conscious Intelligence Operating System (CIOS)

This note shipped with the Conscious Intelligence Operating System (CIOS) source.

```text
GRUB / future native bootloader
             |
             v
     x86_64 entry assembly
             |
             v
        kernel_main()
             |
       +-----+------+
       |            |
      GDT          IDT
       |            |
       |          IRQs
       |            |
       +-----+------+
             |
        kernel core
       /     |      \
 memory   scheduler  syscall
   |         |         |
 pages    timer      future ABI
             |
      CIOS kernel agent
```

## Kernel responsibilities

The kernel owns hardware and isolation primitives. Userland AI components run
outside kernel privilege. The AI supervisor may request a new kernel build, but
the resulting kernel is a separate immutable artifact.

## Planned subsystems

- architecture abstraction
- physical memory manager
- virtual memory
- preemptive scheduler
- process/address-space management
- capability-based security
- system calls
- PCI
- ACPI
- APIC/SMP
- timers
- block devices
- VFS
- networking
- USB
- graphics
- input
- audio
- power management
- ARM64 support
- RISC-V support
