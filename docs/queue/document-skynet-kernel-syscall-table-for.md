# Document Skynet Kernel Syscall Table For

<!-- drafted by the CIOS dev queue (job #1806, model tier mid); merged on green CI, reported -->
## Document Skynet Kernel Syscall Table for M3

The Skynet kernel syscall table for M3 provides a standardized interface for applications to interact with the underlying operating system. This document outlines the available syscalls and their functionalities.

### Syscall Overview

| Syscall Number | Functionality |
|----------------|---------------|
| 0              | Exit          |
| 1              | Read          |
| 2              | Write         |
| 3              | Open          |
| 4              | Close         |
| 5              | Seek          |
| 6              | Get Time      |
| 7              | Set Time      |
| 8              | Create        |
| 9              | Delete        |
| 10             | Rename        |

### Detailed Descriptions

- **Exit**: Terminates the current process.
- **Read**: Reads data from a specified file descriptor into a buffer.
- **Write**: Writes data from a buffer to a specified file descriptor.
- **Open**: Opens a file and returns a file descriptor.
- **Close**: Closes a file descriptor.
- **Seek**: Moves the read/write position within a file.
- **Get Time**: Retrieves the current system time.
- **Set Time**: Sets the system time.
- **Create**: Creates a new file.
- **Delete**: Deletes an existing file.
- **Rename**: Renames a file.

This syscall table is essential for ensuring compatibility and predictability across different applications running on the Skynet kernel for M3. Each syscall is designed to perform a specific task efficiently and securely, contributing to the robustness of the operating system.
