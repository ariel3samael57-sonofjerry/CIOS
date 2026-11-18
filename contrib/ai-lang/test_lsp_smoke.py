#!/usr/bin/env python3
"""
Smoke test for the minimal AI lang LSP server.
"""

import json
import os
import subprocess
import sys


def send_rpc(proc, obj):
    data = json.dumps(obj).encode("utf-8")
    header = f"Content-Length: {len(data)}\r\n\r\n".encode("ascii")
    proc.stdin.write(header + data)
    proc.stdin.flush()


def read_rpc(proc):
    length = None
    while True:
        line = proc.stdout.readline()
        if not line:
            return None
        s = line.decode("ascii", errors="replace").strip()
        if not s:
            break
        if s.lower().startswith("content-length:"):
            length = int(s.split(":", 1)[1].strip())
    if length is None:
        return None
    body = proc.stdout.read(length)
    return json.loads(body.decode("utf-8"))


def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    server_path = os.path.join(script_dir, "lsp_server.py")
    proc = subprocess.Popen(
        [sys.executable, server_path],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    send_rpc(proc, {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}})
    resp = read_rpc(proc)
    assert resp and resp.get("id") == 1, f"Unexpected response: {resp}"
    assert resp.get("result", {}).get("serverInfo", {}).get("name") == "ai-lang-lsp"
    send_rpc(proc, {"jsonrpc": "2.0", "method": "exit"})
    proc.wait(timeout=5)

if __name__ == "__main__":
    main()
