import time
import random

def matvec(A, x):
    return [sum(a * xi for a, xi in zip(row, x)) for row in A]

def matmul(A, B):
    return [[sum(a * b for a, b in zip(rowA, colB)) for colB in zip(*B)] for rowA in A]

REQUIRED_OPS = ["matvec", "matmul", "solve", "det"]

def missing_ops(available):
    return sorted(set(REQUIRED_OPS) - set(available))

def benchmark(sizes, seed):
    if not sizes:
        raise ValueError("sizes cannot be empty")
    results = []
    rng = random.Random(seed)
    for n in sizes:
        if n < 1:
            raise ValueError("n must be greater than 0")
        A = [[rng.random() for _ in range(n)] for _ in range(n)]
        B = [[rng.random() for _ in range(n)] for _ in range(n)]
        start_time = time.perf_counter()
        result = matmul(A, B)
        elapsed = time.perf_counter() - start_time
        checksum = sum(sum(row) for row in result)
        results.append({"n": n, "seconds": elapsed, "checksum": checksum})
    return results

VECTORS = {
    ("matvec", [[1, 2], [3, 4]], [5, 6]): [17, 39],
    ("matmul", [[1, 2], [3, 4]], [[5, 6], [7, 8]]): [[19, 22], [43, 50]],
}

if __name__ == "__main__":
    for op, A, x in VECTORS:
        result = globals()[op](A, x)
        assert result == VECTORS[(op, A, x)], f"{op} failed"
    print("PASS")
