#!/usr/bin/env python3
"""Thin SEAL Language Server Protocol implementation (paper/testnet only)."""

import json
import sys


def read_message(stream=None):
    """Read one LSP message from a binary or text stream."""
    stream = stream or sys.stdin
    headers = {}
    while True:
        line = stream.readline()
        if not line:
            return None
        if isinstance(line, bytes):
            line = line.decode("utf-8")
        if line in ("\r\n", "\n"):
            break
        if ":" in line:
            key, value = line.split(":", 1)
            headers[key.strip().lower()] = value.strip()
    length = int(headers.get("content-length", "0"))
    if length <= 0:
        return None
    body = stream.read(length)
    if isinstance(body, bytes):
        body = body.decode("utf-8")
    return json.loads(body)


def send_message(message, stream=None):
    """Write one LSP message to a text stream."""
    stream = stream or sys.stdout
    body = json.dumps(message, separators=(",", ":"))
    stream.write(f"Content-Length: {len(body)}\r\n\r\n{body}")
    stream.flush()


def handle_initialize(params):
    return {
        "capabilities": {"textDocumentSync": 1},
        "serverInfo": {"name": "SEAL LSP", "version": "0.1.0"},
    }


def handle_shutdown(params):
    return None


def main():
    while True:
        message = read_message()
        if message is None:
            break
        method = message.get("method")
        request_id = message.get("id")
        if method == "initialize":
            send_message({"jsonrpc": "2.0", "id": request_id, "result": handle_initialize(message.get("params", {}))})
        elif method == "shutdown":
            send_message({"jsonrpc": "2.0", "id": request_id, "result": handle_shutdown(message.get("params", {}))})
        elif method == "exit":
            break
        elif request_id is not None:
            send_message({"jsonrpc": "2.0", "id": request_id, "error": {"code": -32601, "message": "Method not found"}})


if __name__ == "__main__":
    main()
