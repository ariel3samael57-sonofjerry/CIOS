# Drivers D1 Acpi Static Table Parser

<!-- drafted by the CIOS dev queue (job #2249, model tier mid); merged on green CI, reported -->
## Design

The `acpi.c` module is integral to the CIOS operating system kernel, providing essential functionality for managing power states and CPU information through the Advanced Configuration and Power Interface (ACPI). This module includes functions for executing ACPI methods such as power off, reboot, and shutdown, ensuring compatibility with various hardware platforms.

Additionally, the module features an ACPI static table parser, which handles critical tables like RSDP, XSDT, MADT, MCFG, FADT, and HPET. These tables provide necessary configuration data for the system's hardware components. The parser also asserts the presence of the CI (Custom Integrated) system, ensuring that all required resources are available for optimal operation.
