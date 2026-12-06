# Drivers D6 Block Layer

<!-- drafted by the CIOS dev queue (job #2254, model tier mid); merged on green CI, reported -->
## Design Overview

The block layer in CIOS is designed to provide a unified interface for accessing storage devices, supporting both NVMe and virtio-blk protocols. This design aims to generalize block operations such as read, write, and reporting, ensuring compatibility across different hardware platforms.

### Generalization Features

- **Block Size**: Supports variable block sizes up to 4KB, allowing flexibility in data handling.
- **Max Transfer**: Defines maximum transfer sizes to optimize performance and resource utilization.
- **Flush/Discard**: Implements commands for flushing cache and discarding unused blocks, enhancing data integrity and efficiency.
- **Async Completion**: Enables asynchronous operations, improving overall system responsiveness by offloading I/O tasks.

### Architecture

The block layer architecture consists of several key components:

- **Device Initialization**: Initializes supported storage devices (NVMe and virtio-blk) during system boot.
- **Operation Handling**: Provides functions for reading, writing, and reporting on storage devices.
- **Error Handling**: Includes mechanisms to handle errors gracefully, ensuring robust operation even in the presence of failures.

This design ensures that CIOS can efficiently manage various storage devices, providing a reliable foundation for further development and expansion.
