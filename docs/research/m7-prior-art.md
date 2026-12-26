# M7 Prior Art

<!-- drafted by the CIOS dev queue (job #723, model tier mid); merged on green CI, reported -->
## Research: Prior Art and Design Options for Networking Stack (CIOS M7)

Networking stacks in operating systems have evolved significantly over the years. Linux, with its well-established networking capabilities, provides a robust foundation. However, its complexity might not be necessary for a minimalist kernel like CIOS.

seL4, known for its strong security guarantees, includes a simple network stack designed for embedded systems. This could offer insights into secure networking practices without the overhead of full-fledged features.

Redox, another minimalist operating system, has a straightforward approach to networking, focusing on simplicity and performance. Its stack is designed to be lightweight and efficient, which aligns well with CIOS's goals.

Haiku, with its focus on simplicity and efficiency, offers a concise model for designing a networking stack. Its approach emphasizes core functionalities while keeping the implementation as lean as possible.

BSDs, such as FreeBSD and NetBSD, provide a balance between functionality and simplicity. Their modular design allows for easy customization and adaptation to different needs.

Based on these studies, a minimal CIOS design should prioritize simplicity, security, and efficiency. It should include essential protocols like TCP/IP and ICMP, along with basic routing and firewall capabilities. Security should be a priority, leveraging established standards and techniques.

## Proposed Roadmap Items

- **Network Interface Driver**: Implement a basic network interface driver to handle data packets.
- **TCP/IP Stack**: Develop a simplified TCP/IP stack focusing on core functionalities.
- **Firewall Module**: Create a lightweight firewall module to control incoming and outgoing traffic.
- **Routing Table Management**: Implement a basic routing table management system.
- **Packet Filtering**: Add packet filtering capabilities to enhance security.
- **Performance Optimization**: Optimize the stack for low-latency and high-throughput operations.
