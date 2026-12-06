# Skynet `linalg` stdlib (v0.1.1)

Dense linear algebra for simulation and engineering-research apps (job
#2538). Import it with:

```sky
import "linalg";
```

`import "linalg"` is a reserved stdlib name (not a file path). The module is
built into the interpreter; the static (C) backend rejects it like the other
stdlib modules.

A **matrix** is a non-empty list of equal-length rows of `int`/`float`; a
**vector** is a non-empty list of `int`/`float`. Results are always floats.

## Functions

| Call | Result |
| --- | --- |
| `linalg.solve(A, b)` | `Ok` x with A x = b (LU, partial pivoting), or `Err("singular matrix")` |
| `linalg.inv(A)` | `Ok` inverse, or `Err("singular matrix")` |
| `linalg.det(A)` | determinant (`float`; 0.0 for a singular matrix) |
| `linalg.matvec(A, x)` | A x |
| `linalg.matmul(A, B)` | A B |
| `linalg.transpose(A)` | Aᵀ |
| `linalg.residual(A, x, b)` | max \|A x − b\|, to check a solve |

## Errors

- Shape and type mistakes (ragged rows, wrong sizes, non-numbers, wrong
  argument count) are programming errors and **raise**.
- A singular or numerically singular system is data, not a bug, so `solve`
  and `inv` return **`Err`**. The singularity test is relative to the
  largest entry (pivot ≤ 1e-12 × max|aᵢⱼ|), so uniformly scaling a system
  does not change the answer.

## Example

```sky
import "linalg";

// Two-loop resistor network: mesh currents from Kirchhoff's voltage law.
let r = [[15.0, -5.0], [-5.0, 10.0]];
let v = [10.0, 0.0];
let i = unwrap(linalg.solve(r, v));
print(i);                              // [0.8, 0.4]
print(linalg.residual(r, i, v) < 0.000001);
```
