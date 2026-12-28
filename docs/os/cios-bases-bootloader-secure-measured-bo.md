# Cios Bases Bootloader Secure Measured Bo

<!-- drafted by the CIOS dev queue (job #15368, model tier mid); merged on green CI, reported -->
## Design

The CIOS bootloader implements a secure and measured boot chain to ensure kernel integrity before execution. The process begins with firmware verification, where the bootloader validates the digital signature of the kernel image using asymmetric cryptography. This step prevents the execution of tampered or unauthorized code. Upon successful signature verification, the bootloader calculates a cryptographic hash of the kernel binary. This hash is then extended into the Platform Configuration Registers, creating a tamper-evident log of the boot state.

The measured boot phase ensures that every component loaded during initialization is recorded in the measurement log. This includes the kernel image, initial ramdisk, and any early-stage drivers. The bootloader does not trust the host environment; instead, it relies on hardware-backed security features to store and verify these measurements. If a mismatch is detected between the expected and actual hash values, the boot process halts immediately, preventing potential security breaches.

This design separates the trust anchor from the operating system itself. The bootloader acts as the root of trust, establishing a secure boundary before transferring control to the kernel. The kernel then inherits the measured state, allowing higher-level security policies to enforce access controls based on the verified boot chain. This approach ensures that the system starts in a known, secure state, providing a foundation for subsequent security mechanisms. The implementation prioritizes deterministic behavior and minimal attack surface, avoiding complex runtime checks in favor of early, hardware-assisted verification.
