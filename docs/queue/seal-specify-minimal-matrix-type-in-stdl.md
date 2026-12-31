# Seal Specify Minimal Matrix Type In Stdl

<!-- drafted by the CIOS dev queue (job #12716, model tier mid); merged on green CI, reported -->
## SEAL: Specify minimal matrix type in stdlib for linalg apps

The SEAL standard library shall provide a single matrix type `mat<T, R, C>` where `T` is a scalar type, `R` is the row count, and `C` is the column count. Both dimensions are compile-time constants. The type stores elements in row-major order as a flat array of length `R * C` with no padding or metadata. Supported scalar types are `f32`, `f64`, `i32`, `i64`, `u32`, `u64`. The type is trivially copyable and has standard layout.

Construction uses `mat<T, R, C>::from(array<T, R*C>)` or `mat<T, R, C>::zero()`. Element access is `m[row][col]` with bounds checking in debug builds only. Row and column views return `slice<T>` referencing the underlying storage. Transpose returns `mat<T, C, R>` by value. Multiplication `operator*` is defined when the inner dimensions match and returns `mat<T, R1, C2>`. Addition and subtraction require identical dimensions. Scalar multiplication and division are element-wise.

Determinant, inverse, and LU decomposition are provided for square matrices up to 4x4 via compile-time unrolled implementations. Larger matrices delegate to a runtime LAPACK-compatible backend when available; otherwise the operations are unavailable and the program fails to compile. Eigenvalue routines are not included in the minimal type.

The type satisfies the requirements for paper backtest linear algebra: covariance estimation, portfolio optimization, and regime detection. It avoids dynamic allocation, exceptions, and runtime dimension checks in release builds. The specification is complete enough for a conforming implementation to pass the linalg test suite without stubs.
