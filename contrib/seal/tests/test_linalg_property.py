"""Property tests for std/linalg.seal (job #2384), run via the interpreter.

Random integer matrices (fixed seeds) are written into a generated SEAL
program; the program prints det and R, and Python checks A*R == d*I and
det against an exact Fraction-based reference.
"""

import pathlib
import random
import subprocess
import sys
from fractions import Fraction

ROOT = pathlib.Path(__file__).resolve().parents[1]


def ref_det(a):
    n = len(a)
    m = [[Fraction(x) for x in row] for row in a]
    det = Fraction(1)
    for k in range(n):
        p = next((r for r in range(k, n) if m[r][k] != 0), None)
        if p is None:
            return 0
        if p != k:
            m[k], m[p] = m[p], m[k]
            det = -det
        det *= m[k][k]
        for r in range(k + 1, n):
            f = m[r][k] / m[k][k]
            for c in range(k, n):
                m[r][c] -= f * m[k][c]
    return int(det)


def run_seal(a, tmp_path):
    n = len(a)
    sets = "\n".join(
        f"    mat_set(a, {n}, {i}, {j}, {a[i][j]});" for i in range(n) for j in range(n)
    )
    prog = f'''use "std/linalg.seal";
fn main() -> Unit {{
    let a = mat_zero({n});
{sets}
    print(mat_det(a, {n}));
    let r = mat_zero({n});
    print(mat_inverse(a, {n}, r));
    for k in 0..{n * n} {{ print(buf_get(r, k)); }}
    buf_free(a);
    buf_free(r);
}}
'''
    src = tmp_path / "prop.seal"
    src.write_text(prog)
    out = subprocess.run(
        [sys.executable, str(ROOT / "sealc.py"), "run", str(src)],
        capture_output=True, text=True, timeout=60, check=True,
    ).stdout.split()
    vals = [int(x) for x in out]
    return vals[0], vals[1], [vals[2 + i * n: 2 + (i + 1) * n] for i in range(n)]


def test_random_matrices(tmp_path):
    rng = random.Random(2384)
    nonsingular = 0
    for trial in range(25):
        n = 1 + trial % 5
        a = [[rng.randint(-9, 9) for _ in range(n)] for _ in range(n)]
        if trial % 7 == 3 and n > 1:
            a[n - 1] = [2 * x for x in a[0]]  # force singular
        det, d, r = run_seal(a, tmp_path)
        assert det == ref_det(a), (a, det)
        if det == 0:
            assert d == 0
            continue
        nonsingular += 1
        assert abs(d) == abs(det)
        for i in range(n):
            for j in range(n):
                s = sum(a[i][k] * r[k][j] for k in range(n))
                assert s == (d if i == j else 0), (a, i, j)
    assert nonsingular >= 15


def test_zero_pivot_needs_swap(tmp_path):
    a = [[0, 2, 1], [1, 0, 0], [3, 1, 1]]
    det, d, r = run_seal(a, tmp_path)
    assert det == ref_det(a) == -1
    for i in range(3):
        for j in range(3):
            assert sum(a[i][k] * r[k][j] for k in range(3)) == (d if i == j else 0)
