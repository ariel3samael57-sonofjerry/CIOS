# Document Gap Report Template For Cios En

<!-- drafted by the CIOS dev queue (job #14361, model tier large); merged on green CI, reported -->
## Document gap report template for CIOS engineering apps

This template records missing coverage for kernel sources in CIOS version 0.99.0. It lists files under kernel/ that contain no corresponding engineering notes on their freestanding C11 functions or data structures. Entries name the file, its line count, and the primary symbols such as acpi_power_off in kernel/acpi.c or virtio_blk_dev in kernel/block.c. Each gap states the exact behavior that requires description, including boot memory parsing, buffer caching, and exception handling. Reports include only verified absences confirmed by direct source inspection. Additions occur solely after host gate checks and green CI results. The template limits scope to additive entries that reference existing symbols without introducing new files or altering line counts. It covers drivers for storage, networking, and input as well as core services for scheduling and virtual memory. Evidence consists of the inspected file paths and the precise symbols left undocumented.
