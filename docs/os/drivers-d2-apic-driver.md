# Drivers D2 Apic Driver

<!-- drafted by the CIOS dev queue (job #2250, model tier mid); merged on green CI, reported -->
## Design

The APIC (Advanced Programmable Interrupt Controller) driver in CIOS is designed to replace the outdated PIC (Programmable Interrupt Controller) for handling interrupts in both local and I/O spaces. This new driver leverages the capabilities of both the Local APIC and I/O APIC to provide a more efficient and scalable interrupt management system.

The Local APIC handles interrupts within the CPU itself, while the I/O APIC manages interrupts from external devices connected to the motherboard. By integrating both functionalities into a single driver, CIOS aims to simplify the interrupt handling process and improve overall system performance.

This design ensures compatibility with modern hardware architectures while maintaining backward compatibility with older systems. It also facilitates easier maintenance and updates by centralizing interrupt management logic in a single location.
