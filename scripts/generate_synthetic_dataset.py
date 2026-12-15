#!/usr/bin/env python3
import json, random
def gen(n=100):
    return [{"ts":i,"price":100+random.gauss(0,1)} for i in range(n)]
if __name__=="__main__":
    print(json.dumps(gen()))
