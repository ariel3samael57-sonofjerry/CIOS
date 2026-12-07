# Drivers D5 Nvme Hardening

<!-- drafted by the CIOS dev queue (job #2253, model tier mid); merged on green CI, reported -->
## Design Overview

The NVMe driver in CIOS is designed to support basic NVMe operations such as reading and writing data. It implements a polled mode interface, avoiding the use of interrupts for simplicity and compatibility. The driver includes functions for identifying the NVMe device, creating queues, sending commands, and handling responses.

Key features include:
- **Identify Parsing**: The driver parses the NVMe identify command to retrieve essential information about the device.
- **4K LBA Support**: All operations assume a logical block size of 4096 bytes, aligning with standard NVMe requirements.
- **MDTS/PRP Lists**: Multi-dword transfer sizes and PRP (Pointer to Request Payload) lists are supported for efficient data transfers.
- **Flush/FUA Commands**: The driver supports flush and FUA (Force Unit Access) commands to ensure data integrity.
- **Error Handling and Reset**: Basic error handling and reset mechanisms are implemented to manage device failures.
- **Multi-Namespace Support**: The driver can handle multiple namespaces within a single NVMe device.

This design ensures that the NVMe driver is robust, efficient, and easy to integrate into the CIOS kernel while adhering to industry standards.
