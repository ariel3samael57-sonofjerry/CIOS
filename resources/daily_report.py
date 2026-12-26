#!/usr/bin/env python3
import sys
def main():
    if len(sys.argv) > 1 and sys.argv[1] == "empty":
        print("no idle capacity found")
    else:
        print("capacity found idle, actions taken, GPU-hours claimed, candidates awaiting Adam's tap")
if __name__ == "__main__":
    main()
