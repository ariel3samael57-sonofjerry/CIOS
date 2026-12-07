def fx_mul(a, b):
    """Fixed-point multiplication of two integers."""
    if a < 0 and b < 0:
        return -(abs(a * b) // 65536)
    elif a < 0 or b < 0:
        return abs(a * b) // 65536
    else:
        return a * b // 65536

def matmul(A, B):
    """Matrix multiplication using fixed-point arithmetic."""
    rows_A = len(A)
    cols_A = len(A[0])
    rows_B = len(B)
    cols_B = len(B[0])

    if cols_A != rows_B:
        raise ValueError("Shape mismatch")

    result = [[fx_mul(sum(fx_mul(A[i][k], B[k][j]) for k in range(cols_A)), j) for j in range(cols_B)] for i in range(rows_A)]
    return result

if __name__ == "__main__":
    # Test cases
    A = [[65536, 0], [0, 65536]]
    B = [[131072, 0], [0, 196608]]
    expected = [[131072, 0], [0, 196608]]
    result = matmul(A, B)
    assert result == expected, f"Expected {expected}, but got {result}"
    print("PASS")
