# Skynet `fixed` stdlib (Q16.16 fixed point)

Bit-exact fixed-point numerics for engineering apps (job #2625). Import it
with `import "fixed";`. It is a reserved stdlib name, interpreter-only like
`fs`, `ai`, `hash` and `proc` (the static C backend rejects the import).

A fixed-point value is a plain `i64` equal to `floor(x * 65536)`. Only
integer arithmetic is used, so results are identical on every host.

| Call | Result |
| --- | --- |
| `fixed.ONE`, `fixed.FRAC_BITS` | `65536`, `16` |
| `fixed.from_int(n)` | `n << 16` |
| `fixed.to_int(x)` | `x >> 16` (floor) |
| `fixed.ratio(num, den)` | `floor(num / den)` in Q16.16 |
| `fixed.mul(a, b)` | `(a * b) >> 16` (floor) |
| `fixed.div(a, b)` | `(a << 16) // b` (floor); `b == 0` is a fault |
| `fixed.sqrt(x)` | `isqrt(x << 16)`; negative `x` is a fault |
| `fixed.format(x, digits)` | decimal string, `digits` 0..9, truncated |

## Precision guarantee for `sqrt`

`fixed.sqrt(x)` returns the largest `r` with `r * r <= x * 65536`. So the
result is the floor of the true root, and the error is below one ulp
(`2^-16`, about `1.5e-5`). Any result outside the signed 64-bit range is a
fault, never a silent wrap.

The precision harness, `tests/test_stdlib_fixed.py`, checks this:

* the floor property on edge values and 2000 seeded random inputs;
* agreement with a float reference within one ulp;
* that `mul`/`div` round toward negative infinity.

```sky
import "fixed";

let two = fixed.from_int(2);
print(fixed.sqrt(two));               // 92681
print(fixed.format(fixed.sqrt(two), 4)); // 1.4141 (truncated)
```
