def matrix_multiply(a, b):
    """
    Multiply two matrices a and b.

    Args:
        a (list of list of int/float): First matrix.
        b (list of list of int/float): Second matrix.

    Returns:
        list of list of int/float: Resultant matrix after multiplication.
    """
    if len(a[0]) != len(b):
        raise ValueError("Number of columns in first matrix must be equal to number of rows in second matrix")

    result = [[sum(x * y for x, y in zip(row_a, col_b)) for col_b in zip(*b)] for row_a in a]
    return result

if __name__ == "__main__":
    # Test vectors
    a = [
        [1, 2],
        [3, 4]
    ]
    b = [
        [5, 6],
        [7, 8]
    ]

    expected_result = [
        [19, 22],
        [43, 50]
    ]

    result = matrix_multiply(a, b)
    assert result == expected_result, f"Expected {expected_result}, but got {result}"
    print("PASS")
