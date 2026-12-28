# Kamatera Cios Testbed Container Environm

<!-- drafted by the CIOS dev queue (job #15392, model tier mid); merged on green CI, reported -->
## Design

The Kamatera CIOS testbed container environment is designed to provide a reproducible, isolated execution context for kernel development and validation. The primary goal is to ensure that CIOS version 0.99.0 behaves consistently across different hardware configurations without requiring direct access to physical host resources. The container encapsulates the necessary toolchain, including the freestanding C11 compiler and linker, allowing developers to build and test kernel modules in a controlled setting.

Network isolation is a critical component of this design. The container restricts outbound traffic to prevent accidental interactions with live trading systems or external services. This aligns with the strict no-mainnet policy, ensuring that all testing remains within the paper and testnet domains. Internal networking is configured to support virtual network interfaces, enabling the testing of network drivers such as virtio-net and ENA without exposing the host to risk.

Storage management within the container uses virtual block devices to emulate disk subsystems. This allows the kernel to exercise its filesystem implementations, including ext2, FAT, and AIFS, against simulated storage backends. The design ensures that file system operations are tested under realistic conditions while maintaining the integrity of the host system.

The environment also includes a standardized logging mechanism that captures kernel output and test results. This data is used to validate that the kernel meets its performance and stability targets. By standardizing the container image, the team ensures that every developer and CI pipeline uses the same baseline, reducing variability in test outcomes.

Finally, the container design supports rapid iteration by providing pre-configured build scripts and test harnesses. These tools automate the process of compiling kernel modules and running unit tests, allowing developers to focus on code quality rather than environment setup. The result is a robust, secure, and efficient testbed that facilitates the continuous improvement of the CIOS kernel.
