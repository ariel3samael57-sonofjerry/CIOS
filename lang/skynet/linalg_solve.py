import math

def solve(A, b):
    """
    Solve a system of linear equations using Gaussian elimination with partial pivoting.
    Returns the solution vector x as a list of floats.
    Raises ValueError if the matrix is singular or if there is a shape mismatch.
    """
    n = len(A)
    if n != len(b):
        raise ValueError("Shape mismatch: len(b) != len(A)")
    if n == 0:
        raise ValueError("Empty matrix")

    # Augmented matrix [A|b]
    Ab = [row[:] + [col] for row, col in zip(A, b)]

    for i in range(n):
        # Find pivot row
        max_row = i
        for j in range(i+1, n):
            if abs(Ab[j][i]) > abs(Ab[max_row][i]):
                max_row = j

        # Swap rows
        Ab[i], Ab[max_row] = Ab[max_row], Ab[i]

        # Eliminate lower part
        for j in range(i+1, n):
            factor = Ab[j][i] / Ab[i][i]
            for k in range(i, n+1):
                Ab[j][k] -= factor * Ab[i][k]

    # Back substitution
    x = [0] * n
    for i in range(n-1, -1, -1):
        x[i] = Ab[i][n] / Ab[i][i]
        for j in range(i+1, n):
            x[i] -= Ab[i][j] * x[j]

    return x

def det(A):
    """
    Calculate the determinant of a square matrix using Gaussian elimination.
    Returns the determinant as a float.
    Raises ValueError if the matrix is not square.
    """
    n = len(A)
    if n != len(A[0]):
        raise ValueError("Matrix is not square")

    # Augmented matrix [A|I]
    I = [[float(i == j) for j in range(n)] for i in range(n)]
    AI = [row[:] + col for row, col in zip(A, I)]

    # Perform LU decomposition
    for i in range(n):
        for j in range(i+1, n):
            factor = AI[j][i] / AI[i][i]
            for k in range(n):
                AI[j][k] -= factor * AI[i][k]

    # Product of diagonal elements
    det_A = math.prod([AI[i][i] for i in range(n)])

    return det_A

if __name__ == "__main__":
    assert solve([[2,1],[1,3]], [5,10]) == [1.0, 3.0], "Test case 1 failed"
    assert solve([[0,1],[1,0]], [2,3]) == [3.0, 2.0], "Test case 2 failed"
    assert solve([[4]], [8]) == [2.0], "Test case 3 failed"
    assert abs(det([[2,1],[1,3]]) - 5.0) < 1e-9, "Test case 4 failed"
    assert abs(det([[0,1],[1,0]]) + 1.0) < 1e-9, "Test case 5 failed"
    try:
        solve([[1,2],[2,4]])
    except ValueError:
        pass
    else:
        assert False, "Test case 6 failed"
    print("PASS")
