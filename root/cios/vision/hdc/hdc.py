def bind(a, b):
    return [x * y for x, y in zip(a, b)]

def bundle(vectors):
    if not vectors:
        return []
    d = len(vectors[0])
    sums = [sum(v[i] for v in vectors) for i in range(d)]
    return [1 if s > 0 else -1 if s < 0 else 0 for s in sums]
