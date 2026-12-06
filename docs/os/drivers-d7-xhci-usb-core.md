# Drivers D7 Xhci Usb Core

<!-- drafted by the CIOS dev queue (job #2255, model tier mid); merged on green CI, reported -->
## Design

The xHCI minimal polling driver is designed to provide basic USB functionality within the CIOS operating system kernel. It integrates seamlessly with the USB core enumeration process, enabling the system to detect and initialize USB devices. Specifically, it supports HID boot keyboards and mice, ensuring essential input devices are operational upon system startup. This design prioritizes simplicity and efficiency, making it suitable for resource-constrained environments while still providing necessary USB support.
