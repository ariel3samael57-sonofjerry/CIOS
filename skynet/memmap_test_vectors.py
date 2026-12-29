#!/usr/bin/env python3
"""Generate memory map test vectors for CIOS kernel."""

import json
import sys

def generate_vectors():
    vectors = []
    # Test 1: Basic allocation
    vectors.append({
        "name": "basic_alloc",
        "input": {"size": 4096, "align": 4096},
        "expected": {"status": "ok", "addr": 0x1000, "size": 4096}
    })
    # Test 2: Alignment requirement
    vectors.append({
        "name": "aligned_alloc",
        "input": {"size": 1024, "align": 256},
        "expected": {"status": "ok", "addr": 0x2000, "size": 1024}
    })
    # Test 3: Invalid alignment
    vectors.append({
        "name": "invalid_align",
        "input": {"size": 100, "align": 0},
        "expected": {"status": "error", "code": "EINVAL"}
    })
    # Test 4: Zero size
    vectors.append({
        "name": "zero_size",
        "input": {"size": 0, "align": 4096},
        "expected": {"status": "error", "code": "EINVAL"}
    })
    # Test 5: Large allocation
    vectors.append({
        "name": "large_alloc",
        "input": {"size": 1048576, "align": 4096},
        "expected": {"status": "ok", "addr": 0x100000, "size": 1048576}
    })
    return vectors

def main():
    vectors = generate_vectors()
    json.dump(vectors, sys.stdout, indent=2)
    sys.stdout.write("\n")

if __name__ == "__main__":
    main()
