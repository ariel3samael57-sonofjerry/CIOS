#!/usr/bin/env python3
import json, sys
def robust_load(s):
    try:
        return json.loads(s)
    except json.JSONDecodeError:
        return []
def main():
    data = sys.stdin.read()
    ranges = robust_load(data)
    for r in ranges:
        print(r)
if __name__ == "__main__":
    main()
