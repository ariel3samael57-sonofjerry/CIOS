# Draft Spec For Dimensionally Aware Numer

<!-- drafted by the CIOS dev queue (job #2102, model tier mid); merged on green CI, reported -->
## Draft spec for dimensionally-aware numeric literals in Skynet

Skynet adds dimensionally-aware numeric literals as a language capability aimed at engineering applications. The feature attaches unit information to numeric values so that operations can check dimensional consistency at evaluation time. Integration occurs through the existing compiler structure and shell interfaces already present in the kernel sources. Literals encode a magnitude together with a dimension tag such as length, mass, or time. Arithmetic operators apply rules that reject mismatched dimensions while permitting valid conversions. The design stays within the freestanding C11 limits used across kernel components. Changes remain additive and follow the established patch format for review. Documentation for the capability resides in the queue directory. Validation draws on prior successful test vector outcomes rather than new kernel builds. The specification supports portable use across architectures without reliance on external services.
