"""Read-only Bitcoin reader for Skynet (stdlib only).

Reads blocks and transactions from the mempool.space public API
(https://mempool.space/api). Read-only: no wallets, no sends, no keys.

The HTTP transport is injected by the caller: this module never imports a
network library, so the Skynet interpreter tree stays network-free (see
tests/test_examples.py::test_interpreter_is_stdlib_only). A transport is a
callable ``transport(url, timeout) -> bytes`` that GETs ``url`` and returns
the response body. Host-side wiring with urllib looks like this (in host
code, outside the skynet tree):

    import urllib.request

    def urllib_transport(url, timeout):
        with urllib.request.urlopen(url, timeout=timeout) as resp:
            return resp.read()

    client = MempoolClient(urllib_transport)

Tests are mocked offline (see lang/skynet/tests/test_web3_bitcoin.py)
with a fake transport, so they never touch the network.
"""

from __future__ import annotations

import json
from typing import Any, Callable, Dict, List, Optional

DEFAULT_BASE_URL = "https://mempool.space/api"
DEFAULT_TIMEOUT = 10
_HEX_DIGITS = frozenset("0123456789abcdefABCDEF")


class MempoolError(Exception):
    """Raised when a mempool.space read fails."""


def is_valid_hash(value: str) -> bool:
    """True if `value` looks like a block hash or txid (64 hex chars)."""
    return (isinstance(value, str) and len(value) == 64
            and all(c in _HEX_DIGITS for c in value))


class MempoolClient:
    """Minimal read-only client for the mempool.space API."""

    def __init__(self, transport: Callable,
                 base_url: str = DEFAULT_BASE_URL,
                 timeout: int = DEFAULT_TIMEOUT) -> None:
        if not callable(transport):
            raise ValueError("transport must be a callable")
        if not base_url.startswith(("http://", "https://")):
            raise ValueError("base_url must be an http(s) URL")
        self.transport = transport
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def _get(self, path: str) -> Any:
        url = self.base_url + path
        try:
            raw = self.transport(url, self.timeout)
        except MempoolError:
            raise
        except Exception as exc:
            raise MempoolError("transport error: %s" % (exc,))
        if isinstance(raw, str):
            raw = raw.encode("utf-8")
        try:
            return json.loads(raw.decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            raise MempoolError("invalid JSON from %s" % (url,))

    def get_tip_height(self) -> int:
        """Current tip height (GET /blocks/tip/height, plain number)."""
        result = self._get("/blocks/tip/height")
        if not isinstance(result, int):
            raise MempoolError("unexpected tip height: %r" % (result,))
        return result

    def get_block(self, block_hash: str) -> Dict[str, Any]:
        """Block header/extras by hash (GET /block/<hash>)."""
        if not is_valid_hash(block_hash):
            raise ValueError("invalid block hash: %r" % (block_hash,))
        result = self._get("/block/" + block_hash)
        if not isinstance(result, dict):
            raise MempoolError("unexpected block payload: %r" % (result,))
        return result

    def get_tx(self, txid: str) -> Dict[str, Any]:
        """Transaction by id (GET /tx/<txid>)."""
        if not is_valid_hash(txid):
            raise ValueError("invalid txid: %r" % (txid,))
        result = self._get("/tx/" + txid)
        if not isinstance(result, dict):
            raise MempoolError("unexpected tx payload: %r" % (result,))
        return result

    def get_block_txids(self, block_hash: str) -> List[str]:
        """Txids in a block (GET /block/<hash>/txids)."""
        if not is_valid_hash(block_hash):
            raise ValueError("invalid block hash: %r" % (block_hash,))
        result = self._get("/block/" + block_hash + "/txids")
        if not isinstance(result, list):
            raise MempoolError("unexpected txids payload: %r" % (result,))
        return result
