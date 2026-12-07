import sys

def simulate_linear(A, x0, steps):
    if steps < 0:
        raise ValueError("Steps cannot be negative")
    if len(x0) != len(A[0]):
        raise ValueError("Shape mismatch between matrix and vector")

    result = [x0]
    for _ in range(steps):
        x_next = [sum(a * b for a, b in zip(row, x0)) for row in A]
        result.append(x_next)
        x0 = x_next

    return result

if __name__ == "__main__":
    # Test cases
    A1 = [[0, 1], [1, 0]]
    x0_1 = [1, 2]
    steps_1 = 2
    assert simulate_linear(A1, x0_1, steps_1) == [[1, 2], [2, 1], [1, 2]], "Test case 1 failed"

    A2 = [[2, 0], [0, 3]]
    x0_2 = [1, 1]
    steps_2 = 2
    assert simulate_linear(A2, x0_2, steps_2) == [[1, 1], [2, 3], [4, 9]], "Test case 2 failed"

    A3 = [[1, 2], [3, 4]]
    x0_3 = [1, 1]
    steps_3 = 0
    assert simulate_linear(A3, x0_3, steps_3) == [[1, 1]], "Test case 3 failed"

    print("PASS")
