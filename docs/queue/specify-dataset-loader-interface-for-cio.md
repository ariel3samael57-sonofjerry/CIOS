# Specify Dataset Loader Interface For Cio

<!-- drafted by the CIOS dev queue (job #1810, model tier mid); merged on green CI, reported -->
## Specify Dataset Loader Interface for CIOS Experiment Tooling

The CIOS experiment tooling requires a robust dataset loader interface to facilitate research and testing. This interface should support multiple data sources, including Paper or testnet environments, ensuring flexibility and adaptability.

To achieve this, we propose using the `cios-model` library as the primary data source. If `cios-model` is unavailable, the system should fall back to using the `chain-gemini`, `groq`, and `openrouter` services. As a final resort, the tooling should utilize a local dataset loader.

This multi-layered approach ensures that the CIOS experiment tooling can operate effectively across different environments, providing a reliable foundation for research and development activities.
