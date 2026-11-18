#!/usr/bin/env python3
"""Smoke test for the thin SEAL LSP."""

import io
import json
import unittest

from lsp import handle_initialize, read_message, send_message


class SealLspSmokeTest(unittest.TestCase):
    def test_initialize_capabilities(self):
        result = handle_initialize({})
        self.assertEqual(result["serverInfo"]["name"], "SEAL LSP")
        self.assertEqual(result["capabilities"]["textDocumentSync"], 1)

    def test_message_round_trip(self):
        out = io.StringIO()
        send_message({"jsonrpc": "2.0", "id": 1, "result": None}, out)
        raw = out.getvalue()
        self.assertTrue(raw.startswith("Content-Length: "))
        body = raw.split("\r\n\r\n", 1)[1]
        self.assertEqual(json.loads(body)["id"], 1)

    def test_read_message(self):
        body = json.dumps({"jsonrpc": "2.0", "id": 2, "method": "shutdown"})
        stream = io.StringIO(f"Content-Length: {len(body)}\r\n\r\n{body}")
        self.assertEqual(read_message(stream)["method"], "shutdown")


if __name__ == "__main__":
    unittest.main()
