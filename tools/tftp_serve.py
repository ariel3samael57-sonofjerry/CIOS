#!/usr/bin/env python3
"""Minimal TFTP server (RRQ only) for AIOS evolve testing."""
import socket, sys, os

ROOT = sys.argv[1] if len(sys.argv) > 1 else "."
PORT = int(sys.argv[2]) if len(sys.argv) > 2 else 69

def main():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind(("0.0.0.0", PORT))
    print(f"tftp_serve root={ROOT} port={PORT}", flush=True)
    while True:
        data, addr = sock.recvfrom(516)
        if len(data) < 4:
            continue
        op = (data[0] << 8) | data[1]
        if op != 1:  # RRQ
            continue
        # parse filename
        rest = data[2:]
        parts = rest.split(b"\x00")
        filename = parts[0].decode("ascii", "ignore")
        path = os.path.join(ROOT, os.path.basename(filename))
        print(f"RRQ {filename} from {addr} -> {path}", flush=True)
        try:
            with open(path, "rb") as f:
                content = f.read()
        except OSError as e:
            err = bytes([0, 5, 0, 1]) + str(e).encode() + b"\x00"
            sock.sendto(err, addr)
            continue
        # send DATA blocks from ephemeral socket so client ACKs come back here
        ds = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        ds.bind(("0.0.0.0", 0))
        block = 1
        off = 0
        while True:
            chunk = content[off:off+512]
            pkt = bytes([0, 3, (block >> 8) & 0xff, block & 0xff]) + chunk
            for _ in range(5):
                ds.sendto(pkt, addr)
                ds.settimeout(2.0)
                try:
                    ack, a2 = ds.recvfrom(32)
                    if len(ack) >= 4 and ack[1] == 4:
                        ab = (ack[2] << 8) | ack[3]
                        if ab == block:
                            break
                except socket.timeout:
                    continue
            off += len(chunk)
            block += 1
            if len(chunk) < 512:
                break
        ds.close()
        print(f"sent {len(content)} bytes in {block-1} blocks", flush=True)

if __name__ == "__main__":
    main()
