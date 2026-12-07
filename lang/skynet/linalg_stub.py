#!/usr/bin/env python3

# Linear Algebra Stub Module for Skynet

def add_vectors(v1, v2):
    """Add two vectors element-wise."""
    return [x + y for x, y in zip(v1, v2)]

def subtract_vectors(v1, v2):
    """Subtract two vectors element-wise."""
    return [x - y for x, y in zip(v1, v2)]

def dot_product(v1, v2):
    """Compute the dot product of two vectors."""
    return sum(x * y for x, y in zip(v1, v2))

def matrix_multiply(A, B):
    """Multiply two matrices."""
    return [[sum(a * b for a, b in zip(row_A, col_B)) for col_B in zip(*B)] for row_A in A]

if __name__ == "__main__":
    # Test vectors
    v1 = [1, 2, 3]
    v2 = [4, 5, 6]
    A = [[1, 2], [3, 4]]
    B = [[5, 6], [7, 8]]

    # Tests
    assert add_vectors(v1, v2) == [5, 7, 9], "Vector addition failed"
    assert subtract_vectors(v1, v2) == [-3, -3, -3], "Vector subtraction failed"
    assert dot_product(v1, v2) == 32, "Dot product failed"
    assert matrix_multiply(A, B) == [[19, 22], [43, 50]], "Matrix multiplication failed"

    print("PASS")
