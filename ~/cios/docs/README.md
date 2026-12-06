# Readme

<!-- drafted by the CIOS dev queue (job #454, model tier mid); merged on green CI, reported -->
## Project Overview and Documentation Index

CIOS is a small, freestanding C11 operating system kernel designed for educational and experimental purposes. Version 0.99.0 focuses on core system stability, portable architecture support, and self-learning organizational principles. The kernel sources reside in the kernel/ directory, implementing essential subsystems including memory management, process scheduling, virtual file systems, and network stack components.

The primary goal of CIOS is to provide a transparent, auditable foundation for understanding operating system internals. It supports multiple architectures, including x86-64, aarch64, and riscv64, through portable abstraction layers. The system integrates a minimal C compiler, cios-cc, to support kernel shell operations without external dependencies. Network capabilities include support for standard protocols like TCP, UDP, and DHCP, as well as specialized drivers for cloud environments such as Amazon ENA and virtio devices.

Architecture-wise, CIOS separates concerns into distinct modules. The pmm.c and heap.c files handle physical and virtual memory allocation. The sched.c and proc.c modules manage process execution and context switching. The vfs.c and diskfs.c files provide file system abstraction, supporting the AIFS image format. Network functionality is distributed across ipv4.c, tcp.c, and udp.c, with hardware-specific drivers in ena.c and virtio_net.c. The shell.c and shell_port.c files provide user interaction interfaces, while gui.c implements the desktop environment.

This documentation index serves as the entry point for all project materials. It organizes technical references, architectural diagrams, and development guides. The self-learning-organization-guide informs the project's approach to continuous improvement and knowledge retention. All documentation remains strictly factual, avoiding secret values or sensitive configuration data. Developers should consult specific module files for implementation details and use the provided index to navigate subsystem-specific documentation. The project emphasizes clean separation of concerns, portability, and maintainability across supported hardware platforms.
