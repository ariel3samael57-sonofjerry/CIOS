# Document Linear Algebra Gap Report From 

<!-- drafted by the CIOS dev queue (job #12820, model tier large); merged on green CI, reported -->
## Linear Algebra Gap Report from Physics Simulation Application

The engineering gap in the physics simulation application centers on missing linear algebra primitives for matrix operations and vector transformations required by the kernel's simulation modules. Paper and testnet environments only apply here with no mainnet exposure or live credentials involved. The cios-model processes the report first, falling back through gemini, groq, openrouter, and local instances when needed. Real logic must reside in the target file rather than stubs or comments. Tests must demonstrate failure before the update and pass afterward, with host gate verification and green CI status providing evidence through output logs and the applied change. The resulting document records these steps in sequence to close the identified shortfall while maintaining strict separation from any production paths.
