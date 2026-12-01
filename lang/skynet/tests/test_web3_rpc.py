"""Offline (mocked) tests for skynet.web3.rpc."""

import json

import pytest

from skynet.web3.rpc import JsonRpcClient, RpcError, hex_to_int, is_valid_address

ADDR = "0x" + "ab" * 20
ENDPOINT = "http://127.0.0.1:8545"


class FakeTransport:
    """Records POSTs and returns a canned JSON-RPC response."""

    def __init__(self, result=None, error=None, raw=None):
        self.calls = []  # (url, data, timeout)
        self._result = result
        self._error = error
        self._raw = raw

    def __call__(self, url, data, timeout=None):
        self.calls.append((url, data, timeout))
        if self._raw is not None:
            return self._raw
        body = {"jsonrpc": "2.0", "id": 1}
        if self._error is not None:
            body["error"] = self._error
        else:
            body["result"] = self._result
        return json.dumps(body).encode("utf-8")


def request_json(transport):
    assert len(transport.calls) == 1
    url, data, _timeout = transport.calls[0]
    assert url == ENDPOINT
    return json.loads(data.decode("utf-8"))


def test_block_number():
    transport = FakeTransport(result="0x10d4f")
    client = JsonRpcClient(ENDPOINT, transport)
    assert client.block_number() == 68943
    req = request_json(transport)
    assert req["method"] == "eth_blockNumber"
    assert req["jsonrpc"] == "2.0"
    assert req["params"] == []


def test_get_balance():
    transport = FakeTransport(result="0xde0b6b3a7640000")
    client = JsonRpcClient(ENDPOINT, transport)
    assert client.get_balance(ADDR) == 10 ** 18
    req = request_json(transport)
    assert req["method"] == "eth_getBalance"
    assert req["params"] == [ADDR, "latest"]


def test_get_balance_at_block():
    transport = FakeTransport(result="0x0")
    client = JsonRpcClient(ENDPOINT, transport)
    assert client.get_balance(ADDR, "0x10d4f") == 0
    assert request_json(transport)["params"] == [ADDR, "0x10d4f"]


def test_eth_call():
    transport = FakeTransport(result="0x" + "00" * 31 + "2a")
    client = JsonRpcClient(ENDPOINT, transport)
    assert client.eth_call(ADDR, "0x70a08231" + "00" * 12 + ADDR[2:]) == "0x" + "00" * 31 + "2a"
    req = request_json(transport)
    assert req["method"] == "eth_call"
    assert req["params"][0]["to"] == ADDR


def test_rpc_error_raises():
    transport = FakeTransport(error={"code": -32601, "message": "method not found"})
    client = JsonRpcClient(ENDPOINT, transport)
    with pytest.raises(RpcError, match="method not found"):
        client.block_number()


def test_invalid_json_raises():
    transport = FakeTransport(raw=b"not json")
    client = JsonRpcClient(ENDPOINT, transport)
    with pytest.raises(RpcError, match="invalid JSON"):
        client.block_number()


def test_missing_result_raises():
    transport = FakeTransport(raw=b'{"jsonrpc": "2.0", "id": 1}')
    client = JsonRpcClient(ENDPOINT, transport)
    with pytest.raises(RpcError, match="no result"):
        client.block_number()


def test_transport_error_raises():
    def boom(url, data, timeout=None):
        raise OSError("connection refused")

    client = JsonRpcClient(ENDPOINT, boom)
    with pytest.raises(RpcError, match="transport error"):
        client.block_number()


def test_invalid_address_rejected():
    client = JsonRpcClient(ENDPOINT, FakeTransport(result="0x0"))
    with pytest.raises(ValueError, match="invalid Ethereum address"):
        client.get_balance("not-an-address")
    with pytest.raises(ValueError, match="invalid Ethereum address"):
        client.eth_call("0x1234", "0x00")


def test_hex_to_int():
    assert hex_to_int("0x0") == 0
    assert hex_to_int("0xff") == 255
    assert hex_to_int("0x10d4f") == 68943
    with pytest.raises(RpcError):
        hex_to_int("123")
    with pytest.raises(RpcError):
        hex_to_int("0xzz")


def test_is_valid_address():
    assert is_valid_address(ADDR)
    assert is_valid_address("0x" + "AB" * 20)
    assert not is_valid_address("0x" + "ab" * 19)
    assert not is_valid_address("ab" * 20)
    assert not is_valid_address("0x" + "zz" * 20)


def test_bad_endpoint_rejected():
    with pytest.raises(ValueError, match="http"):
        JsonRpcClient("ftp://example.com", FakeTransport())


def test_non_callable_transport_rejected():
    with pytest.raises(ValueError, match="transport must be a callable"):
        JsonRpcClient(ENDPOINT, None)
