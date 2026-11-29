# Merge Seal And Skynet Into A Single Lang

<!-- drafted by the CIOS dev queue (job #632, model tier mid); merged on green CI, reported -->
## Merge SEAL and Skynet into a single language

For the development of CIOS, merging SEAL and Skynet into a single language could streamline the development process and reduce complexity. This unified approach would allow developers to leverage a cohesive set of tools and libraries, making it easier to maintain and scale the operating system kernel.

However, keeping SEAL and Skynet separate might offer more flexibility and specialization. Each language could be tailored to specific tasks, potentially leading to more efficient and secure implementations. For instance, SEAL might focus on cryptographic operations, while Skynet could handle network protocols and distributed systems.

Given the constraints of a paper or testnet environment, it is advisable to start with a merged language implementation using the cios-model. This model can serve as a foundation, leveraging fallback chains such as Gemini, Groq, and OpenRouter for various functionalities. Local testing environments can further refine and optimize the performance of both languages.

In conclusion, whether to merge or keep SEAL and Skynet separate depends on the specific needs and goals of the CIOS project. A merged language approach offers simplicity and cohesion, while maintaining separate languages provides specialized capabilities. Given the current requirements, a merged language implementation using the cios-model with fallback chains appears to be the most practical choice for developing CIOS in a paper or testnet environment.
