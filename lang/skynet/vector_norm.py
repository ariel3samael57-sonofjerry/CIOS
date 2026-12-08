"""Vector norms for Skynet numerics (ENGRES apps), queue job #3537.

l1, l2 and linf norms, normalize, dot and cosine over plain Python
sequences. Pure stdlib. The l1_norm/l2_norm/linf_norm names from the
earlier landing stay as aliases.
"""
import math


def l1(v):
    """Sum of absolute values (0.0 for an empty vector)."""
    return float(sum(abs(x) for x in v))


def l2(v):
    """Euclidean length (0.0 for an empty vector)."""
    return math.sqrt(sum(x * x for x in v))


def linf(v):
    """Largest absolute value (0.0 for an empty vector)."""
    return float(max((abs(x) for x in v), default=0.0))


def normalize(v):
    """v / l2(v) element-wise; a zero (or empty) vector raises ValueError."""
    n = l2(v)
    if n == 0:
        raise ValueError("cannot normalize a zero vector")
    return [x / n for x in v]


def dot(a, b):
    """Pairwise product sum; mismatched lengths raise ValueError."""
    if len(a) != len(b):
        raise ValueError(f"length mismatch: {len(a)} vs {len(b)}")
    return float(sum(x * y for x, y in zip(a, b, strict=True)))


def cosine(a, b):
    """dot(a, b) / (l2(a) * l2(b)); a zero vector raises ValueError."""
    da, db = l2(a), l2(b)
    if da == 0 or db == 0:
        raise ValueError("cosine of a zero vector")
    return dot(a, b) / (da * db)


# names used by the earlier landing
l1_norm = l1
l2_norm = l2
linf_norm = linf


def _raises(fn, *args):
    try:
        fn(*args)
    except ValueError:
        return True
    return False


def _check(cond, what="self-test"):
    if not cond:
        raise AssertionError(what)


if __name__ == "__main__":
    tol = 1e-9
    _check(l2([3, 4]) == 5.0)
    _check(l1([-1, 2, -3]) == 6.0)
    _check(linf([-1, 2, -3]) == 3.0)
    _check(l2([]) == 0.0)
    _check(linf([]) == 0.0)
    _check(all(abs(x - y) <= tol for x, y in zip(normalize([3, 4]), [0.6, 0.8], strict=True)))
    _check(len(normalize([3, 4])) == 2)
    _check(dot([1, 2], [3, 4]) == 11.0)
    _check(abs(cosine([1, 0], [0, 1]) - 0.0) <= tol)
    _check(abs(cosine([2, 0], [5, 0]) - 1.0) <= tol)
    _check(_raises(normalize, [0, 0]))
    _check(_raises(dot, [1], [1, 2]))
    print("PASS")
