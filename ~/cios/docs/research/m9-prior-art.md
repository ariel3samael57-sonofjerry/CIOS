# M9 Prior Art

<!-- drafted by the CIOS dev queue (job #727, model tier mid); merged on green CI, reported -->
## Research: Prior Art and Design Options for Package and Update System (CIOS M9)

### Overview

The development of a package and update system for CIOS requires a thorough understanding of existing solutions to ensure efficiency, security, and reliability. This research explores key operating systems such as Linux, seL4, Redox, Haiku, and various BSDs.

### Key Findings

#### Linux
Linux's package management system, APT and YUM, provides robust tools for installing, updating, and managing software packages. However, its complexity can lead to performance issues in resource-constrained environments.

#### seL4
seL4 offers a microkernel architecture with strong isolation guarantees but lacks built-in package management. Developers would need to integrate third-party solutions, which could introduce additional overhead.

#### Redox
Redox uses a custom package manager called `redoxpkg` that is designed for simplicity and ease of use. It supports both local and remote package installations, making it a promising candidate for CIOS.

#### Haiku
Haiku's package management system, `bootctl`, is lightweight and integrates well with the operating system's bootloader. While it may lack advanced features, its simplicity makes it an attractive option for CIOS.

#### BSDs
BSDs, such as FreeBSD and OpenBSD, offer flexible package management systems like `pkg` and `ports`. These systems are known for their stability and security, making them suitable candidates for CIOS.

### Recommended Design

Given the requirements of CIOS, a minimal design incorporating elements from Redox and BSDs is recommended. The proposed system should include:

- **Package Management**: A lightweight package manager similar to `redoxpkg` or `pkg`.
- **Update Mechanism**: An efficient update mechanism that leverages the package manager for downloading and applying updates.
- **Security**: Strong isolation and security features, leveraging lessons from seL4 and other secure kernels.

### Proposed Roadmap Items

- **Design Documentation**: Create detailed design documents outlining the package and update system architecture.
- **Implementation**: Develop the core components of the package and update system.
- **Testing**: Implement comprehensive testing frameworks to validate the system's functionality and security.
- **Integration**: Integrate the package and update system into the CIOS kernel.
- **Documentation**: Write user-friendly documentation for package installation and update processes.
- **Community Engagement**: Engage with the CIOS community to gather feedback and make necessary adjustments.
