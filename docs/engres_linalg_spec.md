## ENGRES Linear Algebra Module Specification

The ENGRES linear algebra module provides fixed-size matrix and vector operations for simulation stepping in paper and testnet environments. All computations use 32-bit fixed-point arithmetic with 16 fractional bits to guarantee deterministic results across architectures. The module exposes matrix multiplication, transpose, LU decomposition with partial pivoting, and vector dot product. Dimensions are compile-time constants bounded by 16×16 to keep stack usage predictable in the kernel.

Each operation returns an ENGRES status code: success, dimension mismatch, singular matrix, or overflow. No dynamic allocation occurs; callers supply pre-allocated output buffers. The API is pure — no global state, no side effects — so simulation steps can be replayed identically. Overflow detection uses saturated arithmetic with explicit flags rather than exceptions.

The module integrates with the existing ENGRES dimensional checker to validate unit consistency at compile time. Matrices carry dimension tags (length, time, mass) that propagate through operations. Mismatched tags produce compile-time errors in the AI lang front end.

Tests cover identity multiplication, random matrix inversion against a reference implementation, and a 100-step Kalman filter simulation comparing fixed-point output to double-precision reference within 0.1% relative error. All tests run in the CIOS test harness without network access.
