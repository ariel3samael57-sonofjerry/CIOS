"""Skynet stdlib module: linalg (v0.1.1).

Dense linear algebra on lists of numbers for simulation apps. See
STDLIB_LINALG.md.

Import with:

    import "linalg";
    let x = unwrap(linalg.solve([[2.0, 1.0], [1.0, 3.0]], [3.0, 5.0]));

A matrix is a non-empty list of equal-length rows of int/float; a vector is
a non-empty list of int/float. Shape mistakes (wrong type, ragged rows,
mismatched sizes) are programming errors and raise. Numerical failures a
program should handle (a singular or near-singular system) come back as
Err. Results are always floats.
"""

from __future__ import annotations

import math

from skynet.env import Binding, Env
from skynet.errors import SkynetError
from skynet.values import Builtin, Module, Result, SkyList, type_name

# Pivot magnitude below which a matrix is treated as singular, relative to
# the largest entry of the input (so the test is scale-invariant).
_SINGULAR_RTOL = 1e-12


def make_linalg_module() -> Module:
    env = Env()
    module = Module("linalg", env)

    def define(name: str, fn) -> None:
        env.bindings[name] = Binding(Builtin(name, fn), False)

    def sky_solve(args: list) -> object:
        _arity("solve", args, 2)
        a = _matrix("solve", args[0])
        b = _vector("solve", args[1])
        n = len(a)
        if len(a[0]) != n:
            raise SkynetError(f"solve() expected a square matrix, got {n}x{len(a[0])}")
        if len(b) != n:
            raise SkynetError(f"solve() vector has {len(b)} entries, matrix has {n} rows")
        lu = _lu(a)
        if lu is None:
            return Result(False, "singular matrix")
        return Result(True, SkyList(_lu_solve(lu, b)))

    def sky_det(args: list) -> object:
        _arity("det", args, 1)
        a = _square("det", args[0])
        lu = _lu(a, allow_singular=True)
        m, _perm, sign = lu
        d = float(sign)
        for i in range(len(m)):
            d *= m[i][i]
        return d

    def sky_inv(args: list) -> object:
        _arity("inv", args, 1)
        a = _square("inv", args[0])
        lu = _lu(a)
        if lu is None:
            return Result(False, "singular matrix")
        n = len(a)
        cols = [_lu_solve(lu, [1.0 if r == c else 0.0 for r in range(n)]) for c in range(n)]
        return Result(True, SkyList([SkyList([cols[c][r] for c in range(n)]) for r in range(n)]))

    def sky_matvec(args: list) -> object:
        _arity("matvec", args, 2)
        a = _matrix("matvec", args[0])
        x = _vector("matvec", args[1])
        if len(a[0]) != len(x):
            raise SkynetError(f"matvec() matrix has {len(a[0])} columns, vector has {len(x)} entries")
        return SkyList([math.fsum(r[j] * x[j] for j in range(len(x))) for r in a])

    def sky_matmul(args: list) -> object:
        _arity("matmul", args, 2)
        a = _matrix("matmul", args[0])
        b = _matrix("matmul", args[1])
        if len(a[0]) != len(b):
            raise SkynetError(f"matmul() shapes {len(a)}x{len(a[0])} and {len(b)}x{len(b[0])} do not align")
        return SkyList([SkyList([math.fsum(r[k] * b[k][j] for k in range(len(b)))
                                 for j in range(len(b[0]))]) for r in a])

    def sky_transpose(args: list) -> object:
        _arity("transpose", args, 1)
        a = _matrix("transpose", args[0])
        return SkyList([SkyList([a[i][j] for i in range(len(a))]) for j in range(len(a[0]))])

    def sky_residual(args: list) -> object:
        """max |A x - b|: lets a program check a solve() result."""
        _arity("residual", args, 3)
        a = _matrix("residual", args[0])
        x = _vector("residual", args[1])
        b = _vector("residual", args[2])
        if len(a[0]) != len(x) or len(a) != len(b):
            raise SkynetError("residual() shapes do not align")
        return max(abs(math.fsum(r[j] * x[j] for j in range(len(x))) - b[i]) for i, r in enumerate(a))

    define("solve", sky_solve)
    define("det", sky_det)
    define("inv", sky_inv)
    define("matvec", sky_matvec)
    define("matmul", sky_matmul)
    define("transpose", sky_transpose)
    define("residual", sky_residual)
    return module


def _lu(a: list, allow_singular: bool = False):
    """Doolittle LU with partial pivoting. Returns (lu, perm, sign) or None
    when singular (unless allow_singular, used by det)."""
    n = len(a)
    m = [list(r) for r in a]
    perm = list(range(n))
    sign = 1
    scale = max(abs(v) for r in m for v in r)
    tol = _SINGULAR_RTOL * scale if scale > 0 else 0.0
    for k in range(n):
        p = max(range(k, n), key=lambda i: abs(m[i][k]))
        if abs(m[p][k]) <= tol:
            if allow_singular:
                m[k][k] = 0.0
                return m, perm, 0
            return None
        if p != k:
            m[k], m[p] = m[p], m[k]
            perm[k], perm[p] = perm[p], perm[k]
            sign = -sign
        for i in range(k + 1, n):
            f = m[i][k] / m[k][k]
            m[i][k] = f
            for j in range(k + 1, n):
                m[i][j] -= f * m[k][j]
    return m, perm, sign


def _lu_solve(lu, b: list) -> list:
    m, perm, _sign = lu
    n = len(m)
    y = [0.0] * n
    for i in range(n):
        y[i] = b[perm[i]] - math.fsum(m[i][j] * y[j] for j in range(i))
    x = [0.0] * n
    for i in range(n - 1, -1, -1):
        x[i] = (y[i] - math.fsum(m[i][j] * x[j] for j in range(i + 1, n))) / m[i][i]
    return x


def _num(name: str, v: object) -> float:
    if type(v) is int or type(v) is float:
        f = float(v)
        if not math.isfinite(f):
            raise SkynetError(f"{name}() got a non-finite number")
        return f
    raise SkynetError(f"{name}() expected numbers, got {type_name(v)}")


def _vector(name: str, v: object) -> list:
    if type(v) is not SkyList:
        raise SkynetError(f"{name}() expected list, got {type_name(v)}")
    if not v.items:
        raise SkynetError(f"{name}() expected a non-empty vector")
    return [_num(name, x) for x in v.items]


def _matrix(name: str, v: object) -> list:
    if type(v) is not SkyList or not v.items:
        raise SkynetError(f"{name}() expected a non-empty list of rows, got {type_name(v)}")
    rows = [_vector(name, r) for r in v.items]
    width = len(rows[0])
    if any(len(r) != width for r in rows):
        raise SkynetError(f"{name}() expected rows of equal length")
    return rows


def _square(name: str, v: object) -> list:
    a = _matrix(name, v)
    if len(a) != len(a[0]):
        raise SkynetError(f"{name}() expected a square matrix, got {len(a)}x{len(a[0])}")
    return a


def _arity(name: str, args: list, expected: int) -> None:
    if len(args) != expected:
        word = "argument" if expected == 1 else "arguments"
        raise SkynetError(f"{name}() expected {expected} {word}, got {len(args)}")
