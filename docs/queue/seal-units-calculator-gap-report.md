# SEAL units calculator: gap report (queue job #3726)

Program: `contrib/seal/examples/units_lib.seal` (library),
`contrib/seal/examples/units_calc.seal` (demo). Test:
`contrib/seal/tests/test_units_calc.seal`, run in CI by
`test_sealc_regression.py::test_seal_suite`.

## What it does

A quantity is a `Qty { v, m, kg, s, ok }`: an Int value plus integer exponents
of metre, kilogram and second. `q_add`/`q_sub` require equal dimensions;
`q_mul`/`q_div` add or subtract exponents; `q_div_int` divides by a plain
number; `q_dimensionless` tests for all-zero exponents. The test derives
speed (m/s), acceleration, force (kg m s^-2), work and kinetic energy (both
kg m^2 s^-2, checked equal), and checks that `m/s + s`, `m - kg`, division by
zero and operations on an invalid quantity all give `ok == false`.

## Missing SEAL features this exercise hit

1. **No dimension or unit types.** The checks above happen at run time, on
   every operation, and only if the author remembers to call the checked
   function. The compiler cannot reject `speed + time`, and nothing stops
   code from reading `q.v` and mixing units directly.
2. **No floating point.** Values are Int in SI base units, so division
   truncates (7 m / 2 s gives 3 m/s) and non-integer scales such as km or
   mph cannot be represented without choosing a fixed-point scale by hand.
3. **No exceptions or generics for errors.** A failed check cannot abort or
   return `Result<Qty, Error>` from a user function (Result is only produced by
   `try_*` builtins), so the library carries an `ok` flag in the struct.
4. **No operator overloading.** `a * b` on quantities must be written
   `q_mul(a, b)`, which makes formulas hard to read.
5. **No Int-to-String conversion.** `print` takes one value per line, so the
   demo prints label, ok, value and the three exponents on separate lines
   instead of "5 m/s".
6. **Imported `main` replaces the importer's `main`.** The library therefore
   has no `main`; see the same note in the 1D wave-equation gap report.
7. **`sealc fmt` removes the space in `if !x`.** The formatter rewrites
   `if !a.ok {` as `if!a.ok {`, which still parses but reads badly. The library
   moves its negations into small helper functions so the formatted source
   stays readable (`fmt --check` is clean).
