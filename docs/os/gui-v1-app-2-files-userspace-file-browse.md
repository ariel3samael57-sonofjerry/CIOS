# Gui V1 App 2 Files Userspace File Browse

<!-- drafted by the CIOS dev queue (job #2174, model tier large); merged on green CI, reported -->
## Design

The files application supplies a windowed userspace file browser that operates within the existing GUI phase. It reuses the VFS layer and the filesystem implementations already present in the kernel sources to display directory contents and allow navigation. The design remains additive and avoids any changes to core kernel files or device drivers.

Window creation and event handling draw directly from the GUI subsystem without introducing new primitives. File operations rely on standard open, read, and directory enumeration calls already supported by ramfs, diskfs, and related modules. This keeps the userspace component small and ensures it functions on all target architectures through the portable shell and HAL paths.

Development follows the recorded practice of merging only after CI passes and of preferring remote verification steps over local shortcuts. No secrets or environment files are referenced. The scope stays limited to essential browsing actions so the implementation can be validated through test vectors and paper evaluation before any broader integration.
