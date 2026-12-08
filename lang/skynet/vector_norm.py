import math

def l1(v):
    return sum(abs(x) for x in v)

def l2(v):
    return math.sqrt(sum(x*x for x in v)) if v else 0.0

def linf(v):
    return max(abs(x) for x in v) if v else 0.0

def normalize(v):
    n = l2(v)
    if n == 0:
        raise ValueError
    return [x / n for x in v]

def dot(a, b):
    if len(a) != len(b):
        raise ValueError
    return sum(x*y for x, y in zip(a, b))

def cosine(a, b):
    da, db = l2(a), l2(b)
    if da == 0 or db == 0:
        raise ValueError
    return dot(a, b) / (da * db)
