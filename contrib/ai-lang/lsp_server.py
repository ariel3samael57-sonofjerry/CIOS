#!/usr/bin/env python3
"""
Minimal LSP server for AI lang (paper/testnet only).
Implements initialize, textDocument/didOpen, and textDocument/hover via JSON-RPC.
"""

import json
import sys


def read_message():
    content_length = None
    while True:
        line = sys.stdin.buffer.readline()
        if not line:
            return None
        line_str = line.decode("ascii", errors="replace").strip()
        if not line_str:
            break
        if line_str.lower().startswith("content-length:"):
            content_length = int(line_str.split(":", 1)[1].strip())
    if content_length is None:
        return None
    body = sys.stdin.buffer.read(content_length)
    if not body:
        return None
    return json.loads(body.decode("utf-8"))


def send_message(obj):
    body = json.dumps(obj).encode("utf-8")
    sys.stdout.buffer.write(f"Content-Length: {len(body)}\r\n\r\n".encode("ascii"))
    sys.stdout.buffer.write(body)
    sys.stdout.buffer.flush()


def handle_request(req):
    method = req.get("method")
    msg_id = req.get("id")

    if method == "initialize":
        result = {
            "capabilities": {
                "hoverProvider": True,
                "textDocumentSync": 1,
            },
            "serverInfo": {
                "name": "ai-lang-lsp",
                "version": "0.1.0",
            },
        }
        send_message({"jsonrpc": "2.0", "id": msg_id, "result": result})
    elif method == "textDocument/hover":
        params = req.get("params", {})
        position = params.get("position", {})
        result = {
            "contents": {
                "kind": "plaintext",
                "value": f"AI lang token at line {position.get('line', 0)} col {position.get('character', 0)}",
            }
        }
        send_message({"jsonrpc": "2.0", "id": msg_id, "result": result})
    elif method == "shutdown":
        send_message({"jsonrpc": "2.0", "id": msg_id, "result": None})
    elif method == "exit":
        sys.exit(0)
    elif msg_id is not None:
        send_message(
            {
                "jsonrpc": "2.0",
                "id": msg_id,
                "error": {"code": -32601, "message": "Method not found"},
            }
        )


def main():
    while True:
        req = read_message()
        if req is None:
            break
        if "method" in req:
            handle_request(req)
        elif "id" in req and "method" not in req:
            pass


if __name__ == "__main__":
    main()
