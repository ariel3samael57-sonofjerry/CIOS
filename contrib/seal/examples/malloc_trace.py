#!/usr/bin/env python3
"""SEAL journal hook example for kernel malloc trace."""
import sys


def trace_malloc():
    print("journal hook: malloc trace engaged")


if __name__ == "__main__":
    trace_malloc()
