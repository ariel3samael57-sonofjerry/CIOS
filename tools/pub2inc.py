#!/usr/bin/env python3
"""Write a C initializer for a 32-byte Ed25519 public key."""
import sys

def main() -> None:
    if len(sys.argv) != 2:
        print("usage: pub2inc.py <public-key>", file=sys.stderr)
        sys.exit(2)
    data = open(sys.argv[1], "rb").read()
    if len(data) != 32:
        print(f"{sys.argv[1]}: expected 32 bytes, got {len(data)}", file=sys.stderr)
        sys.exit(1)
    print(", ".join(str(b) for b in data))

if __name__ == "__main__":
    main()
