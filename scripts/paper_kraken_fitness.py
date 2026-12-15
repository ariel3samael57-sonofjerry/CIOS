#!/usr/bin/env python3
# Paper-only Kraken fitness weight sensitivity
def sensitivity(weights, delta=0.01):
    base = sum(w for w in weights)
    res = []
    for i in range(len(weights)):
        w = list(weights)
        w[i] += delta
        res.append(sum(w) - base)
    return res
if __name__ == "__main__":
    print(sensitivity([1.0, 2.0, 3.0]))
