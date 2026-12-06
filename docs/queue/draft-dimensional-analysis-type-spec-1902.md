# Draft Dimensional Analysis Type Spec For

<!-- drafted by the CIOS dev queue (job #1902, model tier mid); merged on green CI, reported -->
## Draft Dimensional-Analysis Type Spec for SEAL

SEAL utilizes a comprehensive units system for engineering calculations, ensuring accuracy across various domains. The system is designed to support paper and testnet operations, with fallback mechanisms in place for different environments.

The core of the system relies on the `cios-model`, which serves as the primary unit model. In scenarios where `cios-model` is unavailable, the system falls back to `gemini`, followed by `groq`. If all remote sources fail, the system defaults to using a local backup.

This design ensures robustness and reliability, allowing for seamless operation in both development and testing phases without compromising on precision.
