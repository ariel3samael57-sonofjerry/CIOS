# Requeue 4279 Add Sparse Vector Support S

<!-- drafted by the CIOS dev queue (job #17588, model tier mid); merged on green CI, reported -->
## Design

The sparse vector module extends the Skynet simulation core to handle high-dimensional state spaces efficiently. Dense arrays consume excessive memory when most elements are zero, a common trait in large-scale agent simulations. This design introduces a coordinate list format storing only non-zero indices and their corresponding values. The implementation targets the kernel/skynet_fp.c file, adding a new struct to define the sparse container and a set of accessor functions.

The core logic includes a constructor that initializes the vector with a specified capacity, a setter that updates values while maintaining index order, and a getter that performs binary search for retrieval. This approach reduces memory overhead from O(n) to O(k), where k is the number of non-zero elements. The module integrates with the existing fixed-point arithmetic utilities to ensure deterministic behavior across all supported architectures.

To validate the implementation, a new test suite verifies that sparse vectors produce identical results to their dense counterparts for a fixed set of operations. The tests specifically check edge cases such as empty vectors, full capacity, and duplicate index updates. The host gate must pass before merging, ensuring that the new code does not introduce regressions in the existing simulation pipeline.

The patch modifies only the Skynet source files, adhering to the principle of minimal diffs. No changes are made to the build system or CI configuration, as the new code compiles within the existing freestanding C11 environment. The documentation for this feature will be generated automatically from the function comments, ensuring that the API remains self-descriptive. This design prioritizes correctness and memory efficiency, enabling the kernel to support simulations with millions of agents without exhausting the available RAM budget. The sparse vector support is a prerequisite for the upcoming multi-agent reinforcement learning experiments, which require tracking high-dimensional reward signals.
