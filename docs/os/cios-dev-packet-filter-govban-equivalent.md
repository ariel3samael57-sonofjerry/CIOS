# Cios Dev Packet Filter Govban Equivalent

<!-- drafted by the CIOS dev queue (job #15349, model tier mid); merged on green CI, reported -->
## Design

The packet filter implements a government ban equivalent by maintaining a static list of prohibited IP addresses and CIDR ranges. The core logic resides in kernel/sec_deny.c, which currently contains a stub function sec_deny_ingress. This design replaces the stub with a functional lookup mechanism that checks incoming packets against the ban list before they reach the network stack.

The implementation uses a linear search for the initial version, prioritizing simplicity and auditability over complex data structures. Each entry in the ban list stores the network address and prefix length. The filter function iterates through these entries, performing bitwise operations to determine if the source IP matches any banned range. If a match is found, the packet is dropped immediately, and a counter is incremented for telemetry.

This approach ensures deterministic behavior and minimal overhead. The ban list is compiled into the kernel image, allowing for static analysis and verification without runtime configuration risks. Future iterations may support dynamic updates via a secure management interface, but the current scope focuses on a reliable, read-only enforcement mechanism.

The design aligns with CIOS principles by avoiding external dependencies and keeping the logic self-contained within the kernel. It integrates with the existing IPv4 stack in kernel/ipv4.c, where the filter is invoked during packet reception. This placement ensures that banned traffic is discarded at the earliest possible stage, reducing processing load on subsequent layers.

Testing involves unit tests that verify correct rejection of banned IPs and acceptance of allowed ones. Integration tests confirm that the filter does not interfere with legitimate traffic. The implementation must pass all existing CI checks, ensuring no regressions in network functionality. This design provides a robust foundation for future extensions, such as logging or rate limiting, while maintaining the current focus on strict access control.
