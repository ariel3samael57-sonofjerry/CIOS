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

def test_get_block_by_height():
    transport = FakeTransport({"/block-height/881234": BLOCK_HASH})
    client = MempoolClient(transport)
    assert client.get_block_by_height(881234) == BLOCK_HASH
    assert transport.urls == ["https://mempool.space/api/block-height/881234"]


def test_get_block_by_height_rejects_bad_height():
    client = MempoolClient(FakeTransport({}))
    for bad in (-1, "881234", 1.5, True, None):
        with pytest.raises(ValueError, match="invalid block height"):
            client.get_block_by_height(bad)


def test_get_block_by_height_rejects_bad_result():
    transport = FakeTransport({"/block-height/1": "not-a-hash"})
    client = MempoolClient(transport)
    with pytest.raises(MempoolError, match="unexpected block hash"):
        client.get_block_by_height(1)


def test_get_block_status():
    status = {"in_best_chain": True, "height": 881234, "next_best": None}
    transport = FakeTransport({"/block/" + BLOCK_HASH + "/status": status})
    client = MempoolClient(transport)
    assert client.get_block_status(BLOCK_HASH) == status


def test_get_block_status_orphan():
    status = {"in_best_chain": False, "height": 881234, "next_best": BLOCK_HASH}
    transport = FakeTransport({"/block/" + BLOCK_HASH + "/status": status})
    client = MempoolClient(transport)
    assert client.get_block_status(BLOCK_HASH)["in_best_chain"] is False


def test_get_block_status_rejects_bad_shape():
    for bad in ({"height": 1}, {"in_best_chain": "yes"}, {"in_best_chain": True, "height": -1},
                {"in_best_chain": True, "next_best": "xyz"}, "not-a-dict"):
        transport = FakeTransport({"/block/" + BLOCK_HASH + "/status": bad})
        client = MempoolClient(transport)
        with pytest.raises(MempoolError, match="unexpected block status"):
            client.get_block_status(BLOCK_HASH)


def test_get_tx_status_confirmed():
    status = {"confirmed": True, "block_height": 881234, "block_hash": BLOCK_HASH,
              "block_time": 1730000000}
    transport = FakeTransport({"/tx/" + TXID + "/status": status})
    client = MempoolClient(transport)
    assert client.get_tx_status(TXID) == status


def test_get_tx_status_unconfirmed():
    status = {"confirmed": False}
    transport = FakeTransport({"/tx/" + TXID + "/status": status})
    client = MempoolClient(transport)
    assert client.get_tx_status(TXID) == status


def test_get_tx_status_rejects_bad_shape():
    for bad in ({"block_height": 1}, {"confirmed": True},
                {"confirmed": True, "block_height": 1, "block_hash": "xyz"},
                {"confirmed": True, "block_height": -1, "block_hash": BLOCK_HASH}):
        transport = FakeTransport({"/tx/" + TXID + "/status": bad})
        client = MempoolClient(transport)
        with pytest.raises(MempoolError, match="unexpected tx status"):
            client.get_tx_status(TXID)


def test_get_recommended_fees():
    fees = {"fastestFee": 12, "halfHourFee": 10, "hourFee": 8, "economyFee": 5, "minimumFee": 1}
    transport = FakeTransport({"/v1/fees/recommended": fees})
    client = MempoolClient(transport)
    assert client.get_recommended_fees() == fees


def test_get_recommended_fees_rejects_bad_shape():
    for bad in ({"fastestFee": 12}, {"fastestFee": 12, "halfHourFee": 10, "hourFee": 8,
                "economyFee": 5, "minimumFee": -1},
                {"fastestFee": 12, "halfHourFee": 10, "hourFee": 8, "economyFee": 5,
                 "minimumFee": True}):
        transport = FakeTransport({"/v1/fees/recommended": bad})
        client = MempoolClient(transport)
        with pytest.raises(MempoolError, match="unexpected fees"):
            client.get_recommended_fees()


def test_block_txids_entries_validated():
    transport = FakeTransport({"/block/" + BLOCK_HASH + "/txids": [TXID, "xyz"]})
    client = MempoolClient(transport)
    with pytest.raises(MempoolError, match="invalid txid in block txids"):
        client.get_block_txids(BLOCK_HASH)


def test_id_mismatch_rejected():
    other = "00" * 31 + "cd"
    transport = FakeTransport({"/block/" + BLOCK_HASH: {"id": other, "height": 1}})
    client = MempoolClient(transport)
    with pytest.raises(MempoolError, match="mismatched block id"):
        client.get_block(BLOCK_HASH)
    transport = FakeTransport({"/tx/" + TXID: {"txid": other}})
    client = MempoolClient(transport)
    with pytest.raises(MempoolError, match="mismatched txid"):
        client.get_tx(TXID)


def test_negative_tip_height_rejected():
    transport = FakeTransport({"/blocks/tip/height": -1})
    client = MempoolClient(transport)
    with pytest.raises(MempoolError, match="unexpected tip height"):
        client.get_tip_height()


def test_timeout_must_be_positive():
    for bad in (0, -5, "10", None, True):
        with pytest.raises(ValueError, match="positive"):
            MempoolClient(FakeTransport({}), timeout=bad)
    assert MempoolClient(FakeTransport({}), timeout=5).timeout == 5
    assert MempoolClient(FakeTransport({}), timeout=0.5).timeout == 0.5
