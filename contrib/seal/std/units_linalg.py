def add_vectors(v1, v2):
    """Add two vectors element-wise."""
    return [x + y for x, y in zip(v1, v2)]

def subtract_vectors(v1, v2):
    """Subtract two vectors element-wise."""
    return [x - y for x, y in zip(v1, v2)]

def multiply_vector_by_scalar(v, scalar):
    """Multiply each element of a vector by a scalar."""
    return [x * scalar for x in v]

def dot_product(v1, v2):
    """Compute the dot product of two vectors."""
    return sum(x * y for x, y in zip(v1, v2))

if __name__ == "__main__":
    # Test vectors
    v1 = [1, 2, 3]
    v2 = [4, 5, 6]
    scalar = 2

    # Tests
    assert add_vectors(v1, v2) == [5, 7, 9], "Vector addition failed"
    assert subtract_vectors(v1, v2) == [-3, -3, -3], "Vector subtraction failed"
    assert multiply_vector_by_scalar(v1, scalar) == [2, 4, 6], "Scalar multiplication failed"
    assert dot_product(v1, v2) == 32, "Dot product calculation failed"

    print("PASS: All tests passed.")
