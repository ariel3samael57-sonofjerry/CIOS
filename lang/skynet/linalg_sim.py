import sys
def simulate_linear(A, x0, steps):
    if steps < 0 or len(A) != len(x0) or any(len(row) != len(x0) for row in A):
        raise ValueError
    res = [x0[:]]
    x = x0[:]
    for _ in range(steps):
        x = [sum(A[i][j] * x[j] for j in range(len(x))) for i in range(len(A))]
        res.append(x[:])
    return res
if __name__ == "__main__":
    assert simulate_linear([[0,1],[1,0]],[1,2],2) == [[1,2],[2,1],[1,2]]
    assert simulate_linear([[2,0],[0,3]],[1,1],2) == [[1,1],[2,3],[4,9]]
    assert simulate_linear([[1,0],[0,1]],[5,6],0) == [[5,6]]
    print("PASS")
    sys.exit(0)
