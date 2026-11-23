"""Read-only Ethereum JSON-RPC client for Skynet (stdlib only).

Covers the read-only calls the smart-contract track needs: eth_blockNumber,
eth_getBalance and eth_call. There is intentionally no send path: this module
never signs, never sends transactions, and never touches wallets or keys.

The HTTP transport is injected by the caller: this module never imports a
network library, so the Skynet interpreter tree stays network-free (see
tests/test_examples.py::test_interpreter_is_stdlib_only). A transport is a
callable ``transport(url, data, timeout) -> bytes`` that POSTs ``data`` to
``url`` and returns the response body. Host-side wiring with urllib looks
like this (in host code, outside the skynet tree):

    import urllib.request

    def urllib_transport(url, data, timeout):
        req = urllib.request.Request(
            url, data=data, headers={"Content-Type": "application/json"},
            method="POST")
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.read()

    client = JsonRpcClient("https://sepolia.example/rpc", urllib_transport)

Tests are mocked offline (see lang/skynet/tests/test_web3_rpc.py) with a
fake transport, so they never touch the network.
"""

from __future__ import annotations

import json
from typing import Any, Callable, List, Optional

DEFAULT_TIMEOUT = 10
_HEX_DIGITS = frozenset("0123456789abcdefABCDEF")


class RpcError(Exception):
    """Raised when a JSON-RPC call fails (transport, HTTP, or RPC error)."""


def is_valid_address(address: str) -> bool:
    """True if `address` looks like an Ethereum address (0x + 40 hex chars)."""
    if not isinstance(address, str) or len(address) != 42:
        return False
    if not address.startswith(("0x", "0X")):
        return False
    return all(c in _HEX_DIGITS for c in address[2:])


def hex_to_int(value: str) -> int:
    """Parse a 0x-prefixed hex quantity (as returned by eth_* calls)."""
    if not isinstance(value, str) or not value.startswith(("0x", "0X")):
        raise RpcError("expected 0x-prefixed hex quantity, got %r" % (value,))
    try:
        return int(value, 16)
    except ValueError:
        raise RpcError("invalid hex quantity: %r" % (value,))


class JsonRpcClient:
    """Minimal read-only JSON-RPC client over an injected HTTP transport."""

    def __init__(self, endpoint: str, transport: Callable,
                 timeout: int = DEFAULT_TIMEOUT) -> None:
        if not endpoint.startswith(("http://", "https://")):
            raise ValueError("endpoint must be an http(s) URL")
        if not callable(transport):
            raise ValueError("transport must be a callable")
        self.endpoint = endpoint
        self.transport = transport
        self.timeout = timeout
        self._next_id = 1

    def call(self, method: str, params: Optional[List[Any]] = None) -> Any:
        """One JSON-RPC call; returns the `result` field or raises RpcError."""
        payload = {
            "jsonrpc": "2.0",
            "id": self._next_id,
            "method": method,
            "params": params or [],
        }
        self._next_id += 1
        data = json.dumps(payload).encode("utf-8")
        try:
            raw = self.transport(self.endpoint, data, self.timeout)
        except RpcError:
            raise
        except Exception as exc:
            raise RpcError("transport error: %s" % (exc,))
        if isinstance(raw, str):
            raw = raw.encode("utf-8")
        try:
            body = json.loads(raw.decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            raise RpcError("invalid JSON in RPC response")
        if not isinstance(body, dict):
            raise RpcError("invalid RPC response (not an object)")
        if "error" in body and body["error"] is not None:
            err = body["error"]
            msg = err.get("message", err) if isinstance(err, dict) else err
            raise RpcError("RPC error: %s" % (msg,))
        if "result" not in body:
            raise RpcError("invalid RPC response (no result)")
        return body["result"]

    def block_number(self) -> int:
        """Latest block number (eth_blockNumber)."""
        return hex_to_int(self.call("eth_blockNumber"))

    def get_balance(self, address: str, block: str = "latest") -> int:
        """Balance in wei (eth_getBalance). `block` is a tag or 0x height."""
        if not is_valid_address(address):
            raise ValueError("invalid Ethereum address: %r" % (address,))
        return hex_to_int(self.call("eth_getBalance", [address, block]))

    def eth_call(self, to: str, data: str, block: str = "latest") -> str:
        """Read-only contract call (eth_call); returns the 0x result data."""
        if not is_valid_address(to):
            raise ValueError("invalid Ethereum address: %r" % (to,))
        if not isinstance(data, str) or not data.startswith(("0x", "0X")):
            raise ValueError("call data must be a 0x-prefixed hex string")
        result = self.call("eth_call", [{"to": to, "data": data}, block])
        if not isinstance(result, str):
            raise RpcError("invalid eth_call result: %r" % (result,))
        return result
