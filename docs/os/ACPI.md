# Acpi

<!-- drafted by the CIOS dev queue (job #213, model tier mid); needs human review -->
## ACPI via ACPICA Port

CIOS version 0.99.0 currently relies on direct hardware probing through files such as kernel/pci.c and Multiboot2 tags parsed in kernel/mb2.c. To support advanced power management, multiprocessor discovery, and modern platform topology, CIOS plans an integration of the reference ACPI Component Architecture subsystem.

The integration strategy requires implementing the ACPI OS Services Layer, or OSL, within the freestanding C11 kernel tree. Memory allocations requested by ACPICA will map directly onto the kernel heap managed in kernel/heap.c, while physical frame mappings will interface with kernel/pmm.c and kernel/vmm.c. Hardware I/O space and memory-mapped register access routines will tie into primitives established across kernel/pci.c and the existing architecture abstraction layers.

ACPICA will run cooperatively with the CIOS scheduler implemented in kernel/sched.c. Synchronization primitives required by the OSL will be backed by kernel mutexes and thread signaling. Interrupt routing will connect the ACPI subsystem to the interrupt descriptor table initialized in kernel/idt.c and the system call dispatcher in kernel/syscall.c.

Initial milestones focus on parsing the Root System Description Pointer discovered through Multiboot2 or platform memory scans. Once table verification succeeds, the kernel will query the Multiple APIC Description Table to enumerate logical processor cores, complementing features identified via kernel/cpu.c. Subsequent phases will enable ACPI namespace evaluation, system shutdown notifications, and power-state transitions, exposing basic power controls directly through the kernel shell defined in kernel/shell.c.
