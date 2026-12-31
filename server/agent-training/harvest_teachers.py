#!/usr/bin/env python3
"""Harvest teacher demonstrations for CIOS open-weight training targets."""

import os
import sys
import threading

LOAD_THRESHOLD = 6.0
THREADS_LOW_LOAD = 4
THREADS_HIGH_LOAD = 2


def get_system_load() -> float:
    """Return 1-minute load average from os.getloadavg."""
    return os.getloadavg()[0]


def calculate_harvest_threads(load: float | None = None) -> int:
    """Dynamic harvest threads: 4 when load < 6.0, else 2 (phone priority)."""
    current_load = get_system_load() if load is None else load
    if current_load < LOAD_THRESHOLD:
        return THREADS_LOW_LOAD
    return THREADS_HIGH_LOAD


def harvest_worker(worker_id: int) -> None:
    """Worker for teacher demonstration collection."""
    pass


def run_harvest(load: float | None = None) -> int:
    """Launch harvest workers sized dynamically by system load."""
    threads_count = calculate_harvest_threads(load)
    threads = []
    for idx in range(threads_count):
        t = threading.Thread(target=harvest_worker, args=(idx,))
        threads.append(t)
        t.start()
    for t in threads:
        t.join()
    return threads_count


def test_thread_sizing() -> None:
    """Verify dynamic harvest threads for load values 5.9, 6.0, and 6.1."""
    test_cases = [
        (5.9, 4),
        (6.0, 2),
        (6.1, 2),
    ]
    for load_val, expected_threads in test_cases:
        actual = calculate_harvest_threads(load_val)
        assert actual == expected_threads, (
            f"Load {load_val}: expected {expected_threads} threads, got {actual}"
        )
    print("Self-test passed: dynamic thread sizing verified.")


def main() -> int:
    if "--test" in sys.argv:
        test_thread_sizing()
        return 0

    current_load = get_system_load()
    thread_count = calculate_harvest_threads(current_load)
    print(f"System 1-min load: {current_load:.2f}, active harvest threads: {thread_count}")
    run_harvest(current_load)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        sys.exit(130)
    except Exception as exc:
        sys.stderr.write(f"harvest_teachers error: {exc}\n")
        sys.exit(1)
