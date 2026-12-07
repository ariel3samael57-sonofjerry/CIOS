def solve_linear_system(a, b, tol=1e-12):
    n = len(b)
    mat = [row[:] + [b[i]] for i, row in enumerate(a)]
    for i in range(n):
        max_row = max(range(i, n), key=lambda r: abs(mat[r][i]))
        if abs(mat[max_row][i]) < tol:
            raise ValueError("Singular")
        mat[i], mat[max_row] = mat[max_row], mat[i]
        for j in range(i + 1, n):
            factor = mat[j][i] / mat[i][i]
            for k in range(i, n + 1):
                mat[j][k] -= factor * mat[i][k]
    x = [0.0] * n
    for i in range(n - 1, -1, -1):
        x[i] = (mat[i][n] - sum(mat[i][j] * x[j] for j in range(i + 1, n))) / mat[i][i]
    return x

def approx(x, y, tol=1e-9):
    return all(abs(x[i] - y[i]) < tol for i in range(len(x)))

if __name__ == "__main__":
    assert approx(solve_linear_system([[3,1],[1,2]],[9,8]), [2.0,3.0])
    assert approx(solve_linear_system([[2,1,-1],[-3,-1,2],[-2,1,2]],[8,-11,-3]), [2.0,3.0,-1.0])
    try:
        solve_linear_system([[1,2],[2,4]],[3,6])
        assert False
    except ValueError:
        pass
    print("PASS")
