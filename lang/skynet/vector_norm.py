import math

def l1(v):
    return sum(abs(x) for x in v)

def l2(v):
    if not v:
        return 0.0
    return math.sqrt(sum(x * x for x in v))

def linf(v):
    if not v:
        return 0.0
    return max(abs(x) for x in v)

def normalize(v):
    if not v:
        raise ValueError("Cannot normalize an empty vector")
    norm = l2(v)
    if norm == 0.0:
        raise ValueError("Cannot normalize a zero vector")
    return [x / norm for x in v]

def dot(a, b):
    if len(a) != len(b):
        raise ValueError("Dot product requires vectors of the same length")
    return sum(x * y for x, y in zip(a, b))

def cosine(a, b):
    if len(a) != len(b):
        raise ValueError("Cosine similarity requires vectors of the same length")
    norm_a = l2(a)
    norm_b = l2(b)
    if norm_a == 0.0 or norm_b == 0.0:
        raise ValueError("Cannot compute cosine similarity for zero vectors")
    return dot(a, b) / (norm_a * norm_b)

if __name__ == "__main__":
    assert l2([3, 4]) == 5.0
    assert l1([-1, 2, -3]) == 6.0
    assert linf([-1, 2, -3]) == 3.0
    assert l2([]) == 0.0
    assert linf([]) == 0.0
    assert normalize([3, 4]) == [0.6, 0.8], "normalize([3, 4]) should be [0.6, 0.8]"
    assert dot([1, 2], [3, 4]) == 11.0
    assert cosine([1, 0], [0, 1]) == 0.0
    assert cosine([2, 0], [5, 0]) == 1.0
    try:
        normalize([0, 0])
    except ValueError:
        pass
    else:
        assert False, "normalize([0, 0]) should raise ValueError"
    try:
        dot([1], [1, 2])
    except ValueError:
        pass
    else:
        assert False, "dot([1], [1, 2]) should raise ValueError"
    print("PASS")
