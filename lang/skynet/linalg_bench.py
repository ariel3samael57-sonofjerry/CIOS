import random
import time

REQUIRED_OPS = ["matvec", "matmul", "solve", "det"]


def matvec(A, x):
    if not A or not A[0] or len(A[0]) != len(x):
        raise ValueError("shape mismatch")
    m = len(A)
    n = len(A[0])
    if any(len(row) != n for row in A):
        raise ValueError("shape mismatch")
    return [sum(A[i][j] * x[j] for j in range(n)) for i in range(m)]


def matmul(A, B):
    if not A or not A[0] or not B or not B[0] or len(A[0]) != len(B):
        raise ValueError("shape mismatch")
    m = len(A)
    n = len(B[0])
    p = len(B)
    if any(len(row) != p for row in A) or any(len(row) != n for row in B):
        raise ValueError("shape mismatch")
    return [[sum(A[i][k] * B[k][j] for k in range(p)) for j in range(n)] for i in range(m)]


def missing_ops(available):
    avail = set(available)
    return sorted(op for op in REQUIRED_OPS if op not in avail)


def benchmark(sizes, seed):
    if not sizes:
        raise ValueError("sizes empty")
    results = []
    rng = random.Random(seed)
    for n in sizes:
        if n < 1:
            raise ValueError("n<1")
        A = [[rng.random() for _ in range(n)] for _ in range(n)]
        B = [[rng.random() for _ in range(n)] for _ in range(n)]
        start = time.perf_counter()
        C = matmul(A, B)
        elapsed = time.perf_counter() - start
        checksum = sum(sum(row) for row in C)
        results.append({"n": n, "seconds": elapsed, "checksum": checksum})
    return results


if __name__ == "__main__":
    assert matvec([[1, 2], [3, 4]], [5, 6]) == [17, 39]
    assert matmul([[1, 2], [3, 4]], [[5, 6], [7, 8]]) == [[19, 22], [43, 50]]
    assert missing_ops({"matvec"}) == ["det", "matmul", "solve"]
    assert missing_ops(["matvec", "matmul", "solve", "det"]) == []
    b1 = benchmark([2], 1)
    b2 = benchmark([2], 1)
    assert len(b1) == 1 and b1[0]["n"] == 2 and b1[0]["seconds"] >= 0
    assert b1[0]["checksum"] == b2[0]["checksum"]
    try:
        matvec([[1, 2]], [1, 2, 3])
    except ValueError:
        pass
    else:
        assert False
    try:
        matmul([[1, 2]], [[1], [2], [3]])
    except ValueError:
        pass
    else:
        assert False
    try:
        benchmark([], 1)
    except ValueError:
        pass
    else:
        assert False
    try:
        benchmark([0], 1)
    except ValueError:
        pass
    else:
        assert False
    print("PASS")
