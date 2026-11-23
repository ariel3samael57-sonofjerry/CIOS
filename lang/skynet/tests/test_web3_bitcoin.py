"""Offline (mocked) tests for skynet.web3.bitcoin_read."""

import json

import pytest

from skynet.web3.bitcoin_read import (
    MempoolClient,
    MempoolError,
    is_valid_hash,
)

BLOCK_HASH = "00" * 31 + "ab"  # 64 hex chars
TXID = "ff" * 32


class FakeTransport:
    """Returns canned payloads per path; records requested URLs."""

    def __init__(self, routes):
        self.routes = routes  # path -> payload (object) or raw bytes
        self.urls = []

    def __call__(self, url, timeout=None):
        self.urls.append(url)
        path = url.split("/api", 1)[1]
        payload = self.routes[path]
        if isinstance(payload, bytes):
            return payload
        return json.dumps(payload).encode("utf-8")


def test_tip_height():
    transport = FakeTransport({"/blocks/tip/height": 881234})
    client = MempoolClient(transport)
    assert client.get_tip_height() == 881234
    assert transport.urls == ["https://mempool.space/api/blocks/tip/height"]


def test_get_block():
    block = {"id": BLOCK_HASH, "height": 881234, "tx_count": 3120}
    transport = FakeTransport({"/block/" + BLOCK_HASH: block})
    client = MempoolClient(transport)
    assert client.get_block(BLOCK_HASH) == block


def test_get_tx():
    tx = {"txid": TXID, "version": 2, "weight": 561}
    transport = FakeTransport({"/tx/" + TXID: tx})
    client = MempoolClient(transport)
    assert client.get_tx(TXID) == tx


def test_get_block_txids():
    txids = [TXID, "00" * 32]
    transport = FakeTransport({"/block/" + BLOCK_HASH + "/txids": txids})
    client = MempoolClient(transport)
    assert client.get_block_txids(BLOCK_HASH) == txids


def test_invalid_hash_rejected():
    client = MempoolClient(FakeTransport({}))
    with pytest.raises(ValueError, match="invalid block hash"):
        client.get_block("xyz")
    with pytest.raises(ValueError, match="invalid txid"):
        client.get_tx("xyz")


def test_invalid_json_raises():
    transport = FakeTransport({"/blocks/tip/height": b"not json"})
    client = MempoolClient(transport)
    with pytest.raises(MempoolError, match="invalid JSON"):
        client.get_tip_height()


def test_wrong_shape_raises():
    transport = FakeTransport({"/blocks/tip/height": {"height": 1}})
    client = MempoolClient(transport)
    with pytest.raises(MempoolError, match="unexpected tip height"):
        client.get_tip_height()


def test_transport_error_raises():
    def boom(url, timeout=None):
        raise OSError("connection refused")

    client = MempoolClient(boom)
    with pytest.raises(MempoolError, match="transport error"):
        client.get_tip_height()


def test_is_valid_hash():
    assert is_valid_hash(BLOCK_HASH)
    assert is_valid_hash("AB" * 32)
    assert not is_valid_hash("ab" * 31)
    assert not is_valid_hash("zz" * 32)
    assert not is_valid_hash(123)


def test_bad_base_url_rejected():
    with pytest.raises(ValueError, match="http"):
        MempoolClient(FakeTransport({}), base_url="ftp://example.com")


def test_non_callable_transport_rejected():
    with pytest.raises(ValueError, match="transport must be a callable"):
        MempoolClient(None)
