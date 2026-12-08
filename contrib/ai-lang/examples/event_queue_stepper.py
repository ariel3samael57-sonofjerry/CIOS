#!/usr/bin/env python3
"""Simple event-queue simulation stepper (ENGRES, self-contained)."""

import time

def event_queue_stepper(events):
    queue = list(events)
    step = 0
    while queue:
        ev = queue.pop(0)
        print(f"step {step}: {ev}")
        step += 1
        time.sleep(0.01)
    return step

if __name__ == "__main__":
    sample = ["init", "process", "finalize"]
    event_queue_stepper(sample)
