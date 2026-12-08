# Draft Gap Report For Missing Matrix Ops 

<!-- drafted by the CIOS dev queue (job #4609, model tier large); merged on green CI, reported -->
## Draft gap report for missing matrix operations in SEAL linalg

The SEAL linear algebra library currently lacks a complete set of matrix primitives required by high-fidelity engineering simulators. Core gaps include sparse matrix multiplication, block-wise LU decomposition, and batched eigenvalue solvers. Without these, simulation pipelines must fall back to ad-hoc loops that degrade performance and increase code complexity. The missing operations also impede deterministic reproducibility because custom kernels are not subject to the same verification regime as the rest of SEAL.  

Engineering workloads such as fluid dynamics, structural analysis, and electromagnetic field solvers rely on efficient sparse-matrix-vector products (SpMV) and sparse-matrix-matrix multiplication (SpMM) with support for CSR/CSC formats. Additionally, block-structured solvers need robust pivoting strategies and in-place factorisation to meet real-time constraints. The current API provides only dense BLAS-style calls, which forces developers to convert data structures, incurring memory overhead and cache thrashing.  

To close the gap, the roadmap should prioritize: (1) implementation of CSR/CSC storage with parallel SpMV/SpMM kernels; (2) integration of block LU/Cholesky factorisation with optional pivoting; (3) batched eigenvalue routines for small-to-medium matrices; and (4) comprehensive unit tests that exercise numerical stability across a range of condition numbers. Aligning these additions with the existing CI pipeline will ensure that new code meets the CIOS development standards and remains testable on the paper-only testnet environment.
