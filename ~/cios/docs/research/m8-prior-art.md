# M8 Prior Art

<!-- drafted by the CIOS dev queue (job #724, model tier mid); merged on green CI, reported -->
## Research: Prior Art and Design Options for Users and Permissions (CIOS M8)

### Overview

To design a secure and user-friendly operating system kernel like CIOS, it is essential to draw inspiration from established systems while ensuring minimalism and efficiency. This research explores key features and security models from Linux, seL4, Redox, Haiku, and various BSDs.

### Key Findings

#### Linux
Linux offers a robust userspace interface and extensive security features, including SELinux and AppArmor. However, its complexity can lead to performance overhead and increased attack surface.

#### seL4
seL4 provides a strong formal verification foundation, ensuring high security through microkernel architecture. It lacks a traditional userspace, requiring a custom implementation for usability.

#### Redox
Redox aims for simplicity and security by focusing on a single language (Rust). Its design emphasizes ease of use and security without sacrificing performance.

#### Haiku
Haiku's minimalist approach focuses on simplicity and speed. While it lacks advanced security features, its lightweight design makes it an ideal candidate for resource-constrained environments.

#### BSDs
BSDs offer a balance between security and usability. They provide a straightforward userspace and strong security mechanisms, making them suitable for both desktop and server environments.

### Recommended Design

A minimal CIOS design should prioritize simplicity, security, and performance. It should include:

- A microkernel architecture for isolation and security.
- A lightweight userspace built around Rust for ease of development and maintenance.
- Strong security features such as mandatory access controls and secure boot mechanisms.
- A modular design allowing for easy extension and customization.

### Proposed Roadmap Items

- **Security Architect**: Define the core security model and implement mandatory access controls.
- **Userspace Development**: Develop a lightweight userspace environment based on Rust.
- **Performance Optimization**: Optimize the kernel for low-latency and high-throughput operations.
- **Documentation**: Create comprehensive documentation for developers and end-users.
- **Testing Framework**: Implement a robust testing framework to ensure reliability and security.
- **User Interface**: Design a simple and intuitive graphical user interface.
