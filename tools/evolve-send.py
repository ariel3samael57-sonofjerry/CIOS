#!/usr/bin/env python3
"""Send an AIUP package over UDP for AIOS evolve fetch testing.

  ./tools/evolve-send.py <pkg> [--port 9999] [--bind 0.0.0.0]

Listens for AIOS-EVOLVE-GET and replies with the package bytes.
Under QEMU user-net, host is typically reachable as 10.0.2.2 from guest
only for certain services; prefer staging packages via mkfs.aifs / VFS.
"""
import argparse
import socket
import sys
from pathlib import Path

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pkg", type=Path)
    ap.add_argument("--port", type=int, default=9999)
    ap.add_argument("--bind", default="0.0.0.0")
    args = ap.parse_args()
    data = args.pkg.read_bytes()
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind((args.bind, args.port))
    print(f"evolve-send: {args.pkg} ({len(data)} bytes) on {args.bind}:{args.port}")
    while True:
        msg, addr = sock.recvfrom(4096)
        print(f"request from {addr}: {msg[:40]!r}")
        if b"AIOS-EVOLVE" in msg:
            # chunk if large — AIOS expects single datagram for small pkgs
            if len(data) > 60000:
                print("package too large for single UDP datagram", file=sys.stderr)
                continue
            sock.sendto(data, addr)
            print(f"sent {len(data)} bytes to {addr}")

if __name__ == "__main__":
    main()
