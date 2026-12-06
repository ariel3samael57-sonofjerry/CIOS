# Draft Minimal Hdl Gate Primitive Spec Fo

<!-- drafted by the CIOS dev queue (job #3040, model tier large); merged on green CI, reported -->
## Draft minimal HDL gate primitive spec for AI lang

CIOS version 0.99.0 maintains kernel sources exclusively in the kernel directory as freestanding C11 code. Existing components include console output at VGA base address, ACPI power control, buffer cache, block devices, AHCI placeholders, virtio block and network drivers, NVMe polled access, USB MSC and HID support, and multiple network stacks for IPv4, IPv6, TCP, UDP, ARP, and DHCP. These elements provide the current hardware interface layer.

Future hardware interfacing capability requires a minimal HDL gate primitive set expressed through AI lang. The specification must remain paper or testnet only. No mainnet activity, real wallets, keys, or live operations are permitted. Model selection follows the ordered fallback chain of cios-model, gemini, groq, openrouter, and local execution.

The draft limits primitives to basic logic gates and sequential elements sufficient for describing simple device controllers. Integration occurs only after CI passes and changes remain additive. All documentation stays within 300 words, uses plain ASCII, and avoids any fenced constructs. This approach aligns with observed success rates for test vectors and documented scheduler priorities.
