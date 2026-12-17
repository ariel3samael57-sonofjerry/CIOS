#!/usr/bin/env python3
import numpy as np
import json
def gen(n=1000, seed=42):
    np.random.seed(seed)
    regimes = ["bull","bear","side"]
    data = []
    for i in range(n):
        r = regimes[i % 3]
        price = 100 + np.cumsum(np.random.randn(50)* (0.01 if r=="bull" else -0.01 if r=="bear" else 0.001))
        data.append({"id":i,"regime":r,"prices":price.tolist()})
    return data
if __name__ == "__main__":
    ds = gen()
    with open("regime_dataset.json","w") as f:
        json.dump(ds,f)
    print("wrote regime_dataset.json")
