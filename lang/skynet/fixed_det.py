"""Fixed-point matrix determinant for Skynet numerics (job #4792).

Entries are Q16.16 integers (65536 == 1.0), the same format as
fixed_matmul.py. The determinant is computed exactly on the raw integers
with the Bareiss fraction-free algorithm, then scaled back to Q16.16 and
truncated toward zero (the same rounding as fx_mul):

    det(A / 2^16) * 2^16 == det_raw(A) / 2^(16*(n-1))

Pure stdlib, no repo imports. Self-test: python3 lang/skynet/fixed_det.py
"""

FRAC_BITS = 16
ONE = 1 << FRAC_BITS


def _validate(a):
    if not a:
        raise ValueError("empty matrix")
    n = len(a)
    for row in a:
        if len(row) != n:
            raise ValueError("matrix must be square")
    return n


def det_raw(a):
    """Exact determinant of the raw integer matrix (Bareiss, with row swaps)."""
    n = _validate(a)
    m = [[int(x) for x in row] for row in a]
    sign = 1
    prev = 1
    for k in range(n - 1):
        if m[k][k] == 0:
            swap = next((i for i in range(k + 1, n) if m[i][k] != 0), None)
            if swap is None:
                return 0
            m[k], m[swap] = m[swap], m[k]
            sign = -sign
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                m[i][j] = (m[i][j] * m[k][k] - m[i][k] * m[k][j]) // prev
        prev = m[k][k]
    return sign * m[n - 1][n - 1]


def fixed_det(a):
    """Determinant of a Q16.16 square matrix, as Q16.16 (truncated toward zero)."""
    n = _validate(a)
    d = det_raw(a)
    scale = ONE ** (n - 1)
    mag = abs(d) // scale
    return mag if d >= 0 else -mag


def _check(cond):
    if not cond:
        raise AssertionError("self-test failed")


def _raises(fn, *args):
    try:
        fn(*args)
    except ValueError:
        return True
    return False


def _q(rows):
    return [[round(x * ONE) for x in row] for row in rows]


if __name__ == "__main__":
    _check(fixed_det(_q([[5]])) == 5 * ONE)
    _check(fixed_det(_q([[2, 0], [0, 3]])) == 6 * ONE)
    _check(fixed_det(_q([[1, 2], [3, 4]])) == -2 * ONE)
    _check(fixed_det(_q([[1, 2], [2, 4]])) == 0)
    _check(fixed_det(_q([[2, 0, 0], [0, 3, 0], [0, 0, 4]])) == 24 * ONE)
    _check(fixed_det(_q([[1, 2, 3], [4, 5, 6], [7, 8, 10]])) == -3 * ONE)
    # zero leading pivot forces a row swap
    _check(fixed_det(_q([[0, 1], [1, 0]])) == -ONE)
    _check(fixed_det(_q([[0, 2, 0], [3, 0, 0], [0, 0, 4]])) == -24 * ONE)
    # fractions: [[0.5, 0], [0, 0.5]] -> 0.25
    _check(fixed_det(_q([[0.5, 0], [0, 0.5]])) == ONE // 4)
    # det_raw is exact on raw integers
    _check(det_raw([[1, 2], [3, 4]]) == -2)
    _check(_raises(fixed_det, []))
    _check(_raises(fixed_det, [[1, 2, 3], [4, 5, 6]]))
    print("PASS")
