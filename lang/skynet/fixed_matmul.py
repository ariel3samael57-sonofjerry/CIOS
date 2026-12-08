def fx_mul(a, b):
    product = a * b
    sign = 1 if product >= 0 else -1
    return sign * (abs(product) // 65536)

def matmul(A, B):
    if not A or not B or len(A[0]) != len(B):
        raise ValueError("shape mismatch")
    rows = len(A)
    cols = len(B[0])
    inner = len(B)
    C = [[0] * cols for _ in range(rows)]
    for i in range(rows):
        for j in range(cols):
            s = 0
            for k in range(inner):
                s += fx_mul(A[i][k], B[k][j])
            C[i][j] = s
    return C

if __name__ == "__main__":
    assert fx_mul(2*65536, 3*65536) == 6*65536
    assert fx_mul(32768, 32768) == 16384
    assert fx_mul(-65536, 65536) == -65536
    assert fx_mul(-65536, -65536) == 65536
    A = [[65536, 0], [0, 65536]]
    B = [[131072, 0], [0, 196608]]
    assert matmul(A, B) == [[131072, 0], [0, 196608]]
    print("PASS")
