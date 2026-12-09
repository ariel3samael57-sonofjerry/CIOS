#!/usr/bin/env python3
"""SM-5 identity continuity battery (model-swap drift, say-do gap)."""
import hashlib

def compute_drift(baseline, reload, swap):
    return hashlib.sha256((baseline + reload + swap).encode()).hexdigest()[:8]

def say_do_gap(verbal, action):
    return max(0.0, verbal - action)

if __name__ == "__main__":
    print(compute_drift("base", "reload", "swap"), say_do_gap(0.9, 0.6))
