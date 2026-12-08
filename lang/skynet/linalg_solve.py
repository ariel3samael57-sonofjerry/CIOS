import sys


def _gaussian_elim(A, b=None):
    n = len(A)
    if n == 0 or any(len(row) != n for row in A):
        raise ValueError
    if b is not None and len(b) != n:
        raise ValueError
    M = [row[:] for row in A]
    if b is not None:
        M = [row + [b[i]] for i, row in enumerate(M)]
    swap_sign = 1
    for col in range(n):
        pivot = col
        for row in range(col + 1, n):
            if abs(M[row][col]) > abs(M[pivot][col]):
                pivot = row
        if abs(M[pivot][col]) < 1e-12:
            raise ValueError
        if pivot != col:
            M[col], M[pivot] = M[pivot], M[col]
            swap_sign = -swap_sign
        for row in range(col + 1, n):
            factor = M[row][col] / M[col][col]
            for k in range(col, n + (1 if b is not None else 0)):
                M[row][k] -= factor * M[col][k]
    if b is None:
        det = swap_sign
        for i in range(n):
            det *= M[i][i]
        return det
    x = [0.0] * n
    for i in range(n - 1, -1, -1):
        s = M[i][n]
        for j in range(i + 1, n):
            s -= M[i][j] * x[j]
        x[i] = s / M[i][i]
    return x


def solve(A, b):
    return _gaussian_elim(A, b)


def det(A):
    return _gaussian_elim(A)


if __name__ == "__main__":
    assert solve([[2, 1], [1, 3]], [5, 10]) == [1.0, 3.0]
    assert solve([[0, 1], [1, 0]], [2, 3]) == [3.0, 2.0]
    assert solve([[4]], [8]) == [2.0]
    assert det([[2, 1], [1, 3]]) == 5.0
    assert det([[0, 1], [1, 0]]) == -1.0
    try:
        solve([[1, 2], [2, 4]], [1, 2])
    except ValueError:
        pass
    else:
        assert False
    try:
        solve([[1, 2], [3, 4]], [1])
    except ValueError:
        pass
    else:
        assert False
    try:
        det([])
    except ValueError:
        pass
    else:
        assert False
    print("PASS")
    sys.exit(0)
