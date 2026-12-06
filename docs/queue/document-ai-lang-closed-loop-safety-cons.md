# Document Ai Lang Closed Loop Safety Cons

<!-- drafted by the CIOS dev queue (job #904, model tier mid); merged on green CI, reported -->
## Document AI Lang Closed-Loop Safety Constraints

To ensure the safe operation of automated code generation using CIOS, we implement a multi-layered safety framework. The primary model used is `cios-model`, which is designed to operate within strict guidelines and ethical boundaries. In cases where `cios-model` encounters issues or requires additional processing power, it falls back sequentially to `gemini`, `groq`, and finally `openrouter`. For local development and testing purposes, a fallback to a local instance is also available.

All interactions are conducted through paper trading environments, ensuring that no real transactions occur until the specified date of 2026-12-01T06:00:00-05:00. This approach allows us to rigorously test and validate our systems without any financial risk. By adhering to these safety constraints, we can maintain control and integrity throughout the entire process.
