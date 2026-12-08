# SEAL 1D wave-equation simulator: gap report (queue job #3620)

Program: `contrib/seal/examples/wave1d_lib.seal` (solver) and
`contrib/seal/examples/wave_1d.seal` (demo). Test:
`contrib/seal/tests/test_wave1d.seal`, which also runs in CI via
`contrib/seal/tests/test_sealc_regression.py::test_wave1d`.

## What it does

It solves `u_tt = c^2 u_xx` on a string with fixed ends, using the leapfrog
scheme written as `u_next = 2u + L u - u_prev`. `L` is the discrete
Laplacian, built as a matrix and applied with `std/linalg` (`mat_zero`,
`mat_set`, `mat_get`, `mat_mul`). Units are carried by convention: x is in
cells, t is in steps, and c is 1 cell/step, so the Courant number is exactly
1. At Courant 1 the grid solution equals d'Alembert's, so the test checks
exact values, not a tolerance:

- A pulse of height 4 at rest splits into two pulses of height 2 that move
  one cell per step (t = 1..4).
- At t = 5 both halves sit on the fixed ends and are pinned to 0.
- At t = 6 they come back inverted (-2), one cell in from each end.
- At t = 10 they meet at the centre as -4.
- The sum of |u| is conserved whenever the pulses are away from the ends.

## Missing SEAL features this exercise hit

1. **No floating point.** SEAL has only `Int`, so the solver needs a Courant
   number of exactly 1 and an even pulse amplitude (the first step from rest
   halves `L u0`). A general CFL < 1 scheme needs `Float`, or fixed-point
   helpers in std.
2. **No unit or dimension types.** Cells, steps and cells/step exist only in
   comments and names. The compiler cannot reject adding a velocity to a
   displacement.
3. **No matrix-vector product in `std/linalg`.** The state vector is stored as
   column 0 of an n x n matrix so `mat_mul` can be used, which costs O(n^3)
   instead of O(n^2) and allocates n^2 cells per state.
4. **No Int-to-String conversion.** `print` takes one value per line, so the
   demo prints one crest position per line instead of a formatted row.
5. **No `main` scoping across `use`.** When a file that defines `main` is
   imported, its `main` silently replaces the importer's `main`, so a test
   that imports it never runs its own assertions. That is why the solver lives
   in a library file without `main`. `sealc check` should report a
   duplicate `main`.
6. **Interpreter only.** `std/linalg` passes buffers as function arguments,
   which the native backend does not support yet (docs/FEATURE_MATRIX.md).
