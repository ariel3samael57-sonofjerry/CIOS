#!/usr/bin/env python3
"""
Skynet LSP (thin implementation)

This is a minimal Language Server Protocol implementation for the Skynet language.
It provides basic completion, hover, and diagnostics functionality.

Usage:
    python3 lang/skynet/server.py

The server communicates via JSON-RPC over stdin/stdout.
"""

import json
import sys
import os


def read_message():
    """Read a JSON-RPC message from stdin."""
    # Read Content-Length header
    headers = {}
    while True:
        line = sys.stdin.readline()
        if not line:
            return None
        line = line.strip()
        if not line:
            break
        if ':' in line:
            key, value = line.split(':', 1)
            headers[key.strip().lower()] = value.strip()
    
    content_length = int(headers.get('content-length', 0))
    if content_length == 0:
        return None
    
    body = sys.stdin.read(content_length)
    return json.loads(body)


def write_message(message):
    """Write a JSON-RPC message to stdout."""
    body = json.dumps(message)
    header = f"Content-Length: {len(body)}\r\n\r\n"
    sys.stdout.write(header)
    sys.stdout.write(body)
    sys.stdout.flush()


def handle_initialize(params):
    """Handle the initialize request."""
    return {
        "capabilities": {
            "textDocumentSync": 1,  # Full sync
            "completionProvider": {
                "triggerCharacters": [".", " "]
            },
            "hoverProvider": True,
            "diagnosticProvider": True
        },
        "serverInfo": {
            "name": "Skynet LSP",
            "version": "0.1.0"
        }
    }


def handle_initialized(params):
    """Handle the initialized notification."""
    return None


def handle_shutdown(params):
    """Handle the shutdown request."""
    return None


def handle_exit(params):
    """Handle the exit notification."""
    sys.exit(0)


def handle_text_document_did_open(params):
    """Handle textDocument/didOpen notification."""
    return None


def handle_text_document_did_change(params):
    """Handle textDocument/didChange notification."""
    return None


def handle_text_document_did_close(params):
    """Handle textDocument/didClose notification."""
    return None


def handle_completion(params):
    """Handle textDocument/completion request."""
    keywords = ["fn", "let", "if", "else", "while", "for", "match", "pub", "return"]
    return {
        "isIncomplete": False,
        "items": [
            {
                "label": kw,
                "kind": 14,  # Keyword
                "detail": "Skynet keyword"
            }
            for kw in keywords
        ]
    }


def handle_hover(params):
    """Handle textDocument/hover request."""
    return None


def handle_diagnostics(params):
    """Handle textDocument/diagnostic request."""
    return {"items": []}


def main():
    """Main LSP server loop."""
    while True:
        message = read_message()
        if message is None:
            break
        
        method = message.get("method", "")
        params = message.get("params", {})
        id_ = message.get("id")
        
        if method == "initialize":
            result = handle_initialize(params)
        elif method == "initialized":
            result = handle_initialized(params)
        elif method == "shutdown":
            result = handle_shutdown(params)
        elif method == "exit":
            handle_exit(params)
            break
        elif method == "textDocument/didOpen":
            result = handle_text_document_did_open(params)
        elif method == "textDocument/didChange":
            result = handle_text_document_did_change(params)
        elif method == "textDocument/didClose":
            result = handle_text_document_did_close(params)
        elif method == "textDocument/completion":
            result = handle_completion(params)
        elif method == "textDocument/hover":
            result = handle_hover(params)
        elif method == "textDocument/diagnostic":
            result = handle_diagnostics(params)
        else:
            result = None
        
        if id_ is not None:
            write_message({
                "jsonrpc": "2.0",
                "id": id_,
                "result": result
            })


if __name__ == "__main__":
    main()
