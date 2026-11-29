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
        if isinstance(timeout, bool) or not isinstance(timeout, (int, float)) or timeout <= 0:
            raise ValueError("timeout must be a positive number")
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

    @staticmethod
    def _is_int(value) -> bool:
        """True for a real int (bools are not ints here)."""
        return isinstance(value, int) and not isinstance(value, bool)

    def _check_id(self, payload: Dict[str, Any], field: str, expected: str, what: str) -> None:
        """If `payload` carries its own id, it must match what was asked for."""
        actual = payload.get(field)
        if actual is not None and actual != expected:
            raise MempoolError(
                "mismatched %s: asked for %s, got %s" % (what, expected, actual))

    def get_tip_height(self) -> int:
        """Current tip height (GET /blocks/tip/height, plain number)."""
        result = self._get("/blocks/tip/height")
        if not self._is_int(result) or result < 0:
            raise MempoolError("unexpected tip height: %r" % (result,))
        return result

    def get_block(self, block_hash: str) -> Dict[str, Any]:
        """Block header/extras by hash (GET /block/<hash>)."""
        if not is_valid_hash(block_hash):
            raise ValueError("invalid block hash: %r" % (block_hash,))
        result = self._get("/block/" + block_hash)
        if not isinstance(result, dict):
            raise MempoolError("unexpected block payload: %r" % (result,))
        self._check_id(result, "id", block_hash, "block id")
        return result

    def get_tx(self, txid: str) -> Dict[str, Any]:
        """Transaction by id (GET /tx/<txid>)."""
        if not is_valid_hash(txid):
            raise ValueError("invalid txid: %r" % (txid,))
        result = self._get("/tx/" + txid)
        if not isinstance(result, dict):
            raise MempoolError("unexpected tx payload: %r" % (result,))
        self._check_id(result, "txid", txid, "txid")
        return result

    def get_block_txids(self, block_hash: str) -> List[str]:
        """Txids in a block (GET /block/<hash>/txids)."""
        if not is_valid_hash(block_hash):
            raise ValueError("invalid block hash: %r" % (block_hash,))
        result = self._get("/block/" + block_hash + "/txids")
        if not isinstance(result, list):
            raise MempoolError("unexpected txids payload: %r" % (result,))
        for entry in result:
            if not is_valid_hash(entry):
                raise MempoolError("invalid txid in block txids: %r" % (entry,))
        return result

    def get_block_by_height(self, height: int) -> str:
        """Block hash at a height (GET /block-height/<height>, plain string)."""
        if not self._is_int(height) or height < 0:
            raise ValueError("invalid block height: %r" % (height,))
        result = self._get("/block-height/%d" % height)
        if not isinstance(result, str) or not is_valid_hash(result):
            raise MempoolError("unexpected block hash for height %d: %r" % (height, result))
        return result

    def get_block_status(self, block_hash: str) -> Dict[str, Any]:
        """Confirmation status of a block (GET /block/<hash>/status)."""
        if not is_valid_hash(block_hash):
            raise ValueError("invalid block hash: %r" % (block_hash,))
        result = self._get("/block/" + block_hash + "/status")
        if not isinstance(result, dict):
            raise MempoolError("unexpected block status payload: %r" % (result,))
        if not isinstance(result.get("in_best_chain"), bool):
            raise MempoolError("unexpected block status payload: %r" % (result,))
        height = result.get("height")
        if height is not None and (not self._is_int(height) or height < 0):
            raise MempoolError("unexpected block status payload: %r" % (result,))
        next_best = result.get("next_best")
        if next_best is not None and not is_valid_hash(next_best):
            raise MempoolError("unexpected block status payload: %r" % (result,))
        return result

    def get_tx_status(self, txid: str) -> Dict[str, Any]:
        """Confirmation status of a transaction (GET /tx/<txid>/status)."""
        if not is_valid_hash(txid):
            raise ValueError("invalid txid: %r" % (txid,))
        result = self._get("/tx/" + txid + "/status")
        if not isinstance(result, dict):
            raise MempoolError("unexpected tx status payload: %r" % (result,))
        if not isinstance(result.get("confirmed"), bool):
            raise MempoolError("unexpected tx status payload: %r" % (result,))
        if result["confirmed"]:
            height = result.get("block_height")
            if not self._is_int(height) or height < 0:
                raise MempoolError("unexpected tx status payload: %r" % (result,))
            block_hash = result.get("block_hash")
            if not is_valid_hash(block_hash):
                raise MempoolError("unexpected tx status payload: %r" % (result,))
            block_time = result.get("block_time")
            if block_time is not None and (not self._is_int(block_time) or block_time < 0):
                raise MempoolError("unexpected tx status payload: %r" % (result,))
        return result

    def get_recommended_fees(self) -> Dict[str, int]:
        """Recommended fee rates in sat/vB (GET /v1/fees/recommended)."""
        result = self._get("/v1/fees/recommended")
        if not isinstance(result, dict):
            raise MempoolError("unexpected fees payload: %r" % (result,))
        for key in ("fastestFee", "halfHourFee", "hourFee", "economyFee", "minimumFee"):
            value = result.get(key)
            if not self._is_int(value) or value < 0:
                raise MempoolError("unexpected fees payload: %r" % (result,))
        return result
