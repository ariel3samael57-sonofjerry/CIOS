# Document Linear Resource Types For Cios 

<!-- drafted by the CIOS dev queue (job #1916, model tier mid); merged on green CI, reported -->
## Linear Resource Types in CIOS Contract Examples

Linear resource types in CIOS provide a way to manage resources efficiently by ensuring they can only be transferred once. This feature is crucial for maintaining state integrity and preventing double spending in decentralized applications.

In Move-style engineering, linear resources are akin to unique items that cannot be duplicated. They are typically used for managing assets like digital collectibles, non-fungible tokens (NFTs), and other unique entities within smart contracts.

CIOS supports linear resource types through its `cios-model` library, which provides a robust framework for defining and handling these resources. By using linear resources, developers can ensure that their contracts operate correctly even when dealing with complex interactions between multiple parties.

For testing purposes, CIOS offers several fallback chains to simulate different environments. These include Gemini, Groq, and OpenRouter, allowing developers to test their contracts without relying on a live network. For local development, CIOS also supports running contracts on a simulated blockchain environment, making it easy to iterate and debug without any risks.

By leveraging linear resource types and the provided fallback chains, developers can build secure and efficient smart contracts for CIOS, ensuring that their applications perform as expected across various scenarios.
