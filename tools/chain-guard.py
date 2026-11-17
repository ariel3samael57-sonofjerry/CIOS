#!/usr/bin/env python3
import sys

def guard_chain_id(chain_id: int) -> None:
    if chain_id == 1:
        sys.exit("Error: Mainnet chain ID (1) is forbidden. Use testnets only.")

if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: chain-guard.py <chain_id>")
    try:
        cid = int(sys.argv[1])
    except ValueError:
        sys.exit("Error: Invalid chain ID")
    guard_chain_id(cid)
