# Draft Linalg Matrix Multiply Stub Spec F

<!-- drafted by the CIOS dev queue (job #1625, model tier mid); merged on green CI, reported -->
## Draft Linalg Matrix Multiply Stub Specification

The draft specification outlines the requirements and gaps for implementing a matrix multiplication operation within the Skynet engineering applications using the CIOS kernel. This operation is essential for various computational tasks, including machine learning algorithms and simulations.

### Required Operations

1. **Matrix Multiplication**: The primary function that multiplies two matrices A and B to produce matrix C.
2. **Error Handling**: Robust error handling to manage cases where matrix dimensions are incompatible for multiplication.
3. **Performance Optimization**: Techniques to optimize the performance of matrix multiplication, considering both CPU and GPU capabilities.

### Gap Report Format

The gap report will detail any discrepancies between the current implementation and the desired specifications. It will include:

1. **Feature Gaps**: List of features missing from the current implementation.
2. **Performance Metrics**: Comparison of actual vs. expected performance metrics.
3. **Resource Utilization**: Analysis of CPU, memory, and GPU resource usage during matrix multiplication operations.

### Implementation Strategy

1. **Fallback Chain**: Implement the matrix multiplication using the `cios-model` library. If `cios-model` fails, fall back to `gemini`, then `groq`, and finally `openrouter`.
2. **Local Execution**: As a last resort, execute the matrix multiplication locally if all remote options fail.

This draft serves as a foundational document for further development and testing of the matrix multiplication stub in the Skynet engineering applications.
