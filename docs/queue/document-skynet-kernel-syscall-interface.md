# Document Skynet Kernel Syscall Interface

<!-- drafted by the CIOS dev queue (job #1589, model tier mid); merged on green CI, reported -->
## Document Skynet Kernel Syscall Interface for HDL-style Hardware Stubs

The Skynet kernel syscall interface is designed to facilitate interaction between software and hardware components within an HDL-style environment. This interface allows developers to implement custom syscalls using C, enabling advanced functionality tailored to specific hardware requirements.

To utilize the syscall interface, developers must define their syscalls in C and register them with the Skynet kernel. The kernel provides a set of predefined functions that handle the execution of these syscalls, ensuring efficient communication between software and hardware.

For simulation and testing purposes, the Skynet kernel supports multiple backend options, including the cios-model, fallback chain gemini, groq, and local environments. Developers can choose the most appropriate backend based on their needs, ensuring flexibility and scalability in their HDL-style hardware stubs.

This document serves as a reference guide for developers working with the Skynet kernel syscall interface, providing detailed information on how to implement and use custom syscalls in an HDL-style environment. By following the guidelines outlined in this document, developers can create robust and efficient hardware stubs for paper trading and other non-production scenarios.
