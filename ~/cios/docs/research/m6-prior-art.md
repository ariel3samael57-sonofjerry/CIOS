# M6 Prior Art

<!-- drafted by the CIOS dev queue (job #722, model tier mid); merged on green CI, reported -->
## Research: Prior Art and Design Options for Userland libc and Shell (CIOS M6)

### Overview

The development of a userland libc and shell for CIOS, a small operating system kernel, requires understanding existing systems to inform our design choices. This research explores prior art from Linux, seL4, Redox, Haiku, and various BSDs.

### Key Findings

1. **Linux**: Offers a robust libc (`glibc`) and shell (`bash`). However, its complexity makes it unsuitable for a minimalist kernel like CIOS.
   
2. **seL4**: Known for its strong security features, seL4 provides a microkernel architecture but lacks a comprehensive userland stack. It would require significant adaptation to support a basic libc and shell.

3. **Redox**: A modern, secure, and efficient operating system designed from the ground up. Redox's approach to userland is modular and could serve as an inspiration for a lightweight CIOS userland.

4. **Haiku**: A simple, elegant, and highly customizable operating system. Haiku's userland components are lightweight and easy to integrate into a minimal kernel environment.

5. **BSDs**: Various BSDs offer different levels of complexity and customization. For instance, FreeBSD has a well-maintained libc and a versatile shell (`tcsh`).

### Minimal CIOS Design

Given the constraints of a small operating system kernel, a minimal CIOS design should focus on simplicity and efficiency. The following components are essential:

- **libc**: A lightweight implementation of the C standard library tailored for CIOS.
- **Shell**: A simple command-line interface (CLI) that supports basic commands and can be extended later.
- **File System Interface**: Integration with a minimal file system to allow users to interact with the underlying storage.

### Proposed Roadmap Items

- **Develop a Lightweight libc**: Implement a subset of the C standard library suitable for CIOS.
- **Create a Basic Shell**: Design and implement a CLI that supports essential commands.
- **Integrate a Minimal File System**: Choose a lightweight file system and integrate it with the kernel.
- **Test and Validate**: Conduct thorough testing to ensure stability and reliability.
- **Documentation and User Guides**: Write detailed documentation and user guides for developers and end-users.
- **Community Engagement**: Engage with the open-source community to gather feedback and contribute to the project.

This roadmap ensures that CIOS gains a functional userland while maintaining its core principles of simplicity and efficiency.
