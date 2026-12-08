def matrix_multiply(a, b):
    m, n, p = len(a), len(b[0]), len(b)
    c = [[0] * n for _ in range(m)]
    for i in range(m):
        for j in range(n):
            for k in range(p):
                c[i][j] += a[i][k] * b[k][j]
    return c
