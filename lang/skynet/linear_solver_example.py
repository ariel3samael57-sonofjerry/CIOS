#!/usr/bin/env python3

# Linear Solver Example App for Skynet
# This script demonstrates solving a system of linear equations using pure Python.

def solve_linear_system(A, b):
    """
    Solve a system of linear equations Ax = b using Gaussian elimination.
    
    Args:
        A (list of lists of float): Coefficient matrix.
        b (list of float): Right-hand side vector.
        
    Returns:
        list of float: Solution vector x.
    """
    n = len(b)
    # Augmented matrix
    augmented_matrix = [row[:] + [b[i]] for i, row in enumerate(A)]
    # Forward elimination
    for i in range(n):
        max_row = max(range(i, n), key=lambda k: abs(augmented_matrix[k][i]))
        augmented_matrix[i], augmented_matrix[max_row] = augmented_matrix[max_row], augmented_matrix[i]
        for j in range(i + 1, n):
            factor = augmented_matrix[j][i] / augmented_matrix[i][i]
            for k in range(n + 1):
                augmented_matrix[j][k] -= factor * augmented_matrix[i][k]
    # Back substitution
    x = [0] * n
    for i in range(n - 1, -1, -1):
        x[i] = augmented_matrix[i][n] / augmented_matrix[i][i]
        for j in range(i + 1, n):
            x[i] -= augmented_matrix[i][j] * x[j]
    return x

if __name__ == "__main__":
    # Test case
    A = [[3, 1], [1, 2]]
    b = [9, 8]
    solution = solve_linear_system(A, b)
    print("Solution:", solution)  # Should print [2.0, 3.0]
    assert solution == [2.0, 3.0], "Test failed"
