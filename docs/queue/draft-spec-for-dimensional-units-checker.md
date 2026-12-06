# Draft Spec For Dimensional Units Checker

<!-- drafted by the CIOS dev queue (job #1683, model tier mid); merged on green CI, reported -->
## Draft Specification for Dimensional Units Checker in SEAL stdlib

The Dimensional Units Checker is a critical component of the SEAL standard library designed to ensure consistency and accuracy in handling physical quantities across different modules of the CIOS kernel. This checker validates that all operations involving dimensions (e.g., meters, kilograms) adhere to the International System of Units (SI). It uses a combination of static analysis and runtime checks to enforce dimensional consistency.

### Key Features:
- **Static Analysis**: During compilation, the checker analyzes the types and operations to detect any inconsistencies in dimensionality.
- **Runtime Checks**: At runtime, the checker performs additional validations to catch errors that might have been missed during compile-time analysis.
- **Fallback Mechanism**: If the primary sources fail to provide necessary data, the checker falls back to alternative sources such as Gemini, Groq, or OpenRouter for validation.

### Implementation Details:
- **cios-model**: Primary source for dimensional data and validation rules.
- **Gemini**: Fallback source if cios-model fails.
- **Groq**: Alternative fallback source.
- **OpenRouter**: Final fallback option.

This implementation ensures robustness and reliability in managing dimensional units within the CIOS environment, preventing common errors related to unit mismatches that could lead to incorrect calculations or system failures.
