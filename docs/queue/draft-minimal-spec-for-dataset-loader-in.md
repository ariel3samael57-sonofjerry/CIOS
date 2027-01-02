# Draft Minimal Spec For Dataset Loader In

<!-- drafted by the CIOS dev queue (job #8465, model tier mid); merged on green CI, reported -->
## Draft minimal spec for dataset loader in AI lang stdlib

The dataset loader provides a standard interface for reading structured data files into AI language programs during paper backtests and testnet simulations. It supports CSV, JSON Lines, and binary columnar formats with schema validation. The loader operates in freestanding C11 without libc dependencies, using the kernel VFS for file access and the existing csv_reader.c and dataset_loader.c stubs as integration points.

The API exposes three functions: dataset_open(path, format, schema) returns an opaque handle or null on error; dataset_next(handle, row_buffer, max_cols) advances to the next record and returns column count or negative error code; dataset_close(handle) releases resources. Schema is an optional null-terminated array of type descriptors (int, float, string, timestamp) enabling per-column validation and conversion.

Error codes distinguish not found, permission denied, malformed header, type mismatch, and EOF. The loader enforces a configurable row limit and memory budget per session to prevent resource exhaustion in constrained environments. All allocations use the kernel heap with explicit alignment requirements.

Tests verify correct parsing of each supported format, schema enforcement, boundary conditions (empty files, oversized rows, missing columns), and proper cleanup on early termination. The test suite runs in the CI pipeline without network access or external dependencies. Integration with the evolve harness allows dataset-driven fitness evaluation across walk-forward windows.
