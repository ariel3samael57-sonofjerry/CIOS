"""Offline (mocked) tests for skynet.web3.deploy (Sepolia deploy tooling)."""

import json

import pytest

from skynet.web3.deploy import (
    MAINNET_CHAIN_ID,
    SEPOLIA_CHAIN_ID,
    DeployError,
    SepoliaDeployer,
    build_deployment_tx,
    is_sepolia_chain_id,
    is_valid_tx_hash,
)

ADDR = "0x" + "ab" * 20
CONTRACT = "0x" + "cd" * 20
TX_HASH = "0x" + "ff" * 32
BYTECODE = "0x60006000"
SEPOLIA_HEX = "0xaa36a7"  # 11155111


class MethodTransport:
    """Returns a canned result per RPC method; records calls."""

    def __init__(self, results):
        self.results = results  # method -> result (or Exception to raise)
        self.calls = []  # (url, data, timeout)

    def __call__(self, url, data, timeout=None):
        self.calls.append((url, data, timeout))
        req = json.loads(data.decode("utf-8"))
        result = self.results[req["method"]]
        if isinstance(result, Exception):
            raise result
        body = {"jsonrpc": "2.0", "id": req["id"], "result": result}
        return json.dumps(body).encode("utf-8")


class FakeClient:
    """JsonRpcClient over MethodTransport (same request/response handling)."""

    def __init__(self, results):
        from skynet.web3.rpc import JsonRpcClient

        self.transport = MethodTransport(results)
        self._rpc = JsonRpcClient("http://127.0.0.1:8545", self.transport)

    def call(self, method, params=None):
        return self._rpc.call(method, params)

    def methods_called(self):
        return [json.loads(data.decode("utf-8"))["method"]
                for _url, data, _t in self.transport.calls]


def legacy_tx(**overrides):
    kwargs = dict(deployer=ADDR, bytecode=BYTECODE, gas_limit=100000,
                  gas_price=10**9, nonce=0)
    kwargs.update(overrides)
    return build_deployment_tx(**kwargs)


def test_chain_ids():
    assert SEPOLIA_CHAIN_ID == 11155111
    assert MAINNET_CHAIN_ID == 1
    assert is_sepolia_chain_id(11155111) is True
    assert is_sepolia_chain_id(1) is False
    assert is_sepolia_chain_id("11155111") is False
    assert is_sepolia_chain_id(True) is False


def test_build_legacy_tx():
    tx = legacy_tx(constructor_args="0x" + "00" * 32, value=7)
    assert tx["from"] == ADDR
    assert tx["data"] == BYTECODE + "00" * 32
    assert tx["value"] == "0x7"
    assert tx["gas"] == "0x186a0"
    assert tx["gasPrice"] == "0x3b9aca00"
    assert tx["chainId"] == SEPOLIA_HEX
    assert tx["nonce"] == "0x0"
    assert "maxFeePerGas" not in tx


def test_build_eip1559_tx():
    tx = build_deployment_tx(deployer=ADDR, bytecode=BYTECODE, gas_limit=100000,
                             max_fee_per_gas=20 * 10**9,
                             max_priority_fee_per_gas=10**9, nonce=3)
    assert tx["maxFeePerGas"] == "0x4a817c800"
    assert tx["maxPriorityFeePerGas"] == "0x3b9aca00"
    assert "gasPrice" not in tx


def test_build_refuses_non_sepolia_chain():
    for bad in (MAINNET_CHAIN_ID, 137, 0, "11155111", True, None):
        with pytest.raises(DeployError, match="only Sepolia"):
            legacy_tx(chain_id=bad)


def test_build_validates_fields():
    with pytest.raises(DeployError, match="deployer"):
        legacy_tx(deployer="not-an-address")
    for bad_bytecode in ("60006000", "0x", "0x600", "0xzz", 123):
        with pytest.raises(DeployError, match="bytecode"):
            legacy_tx(bytecode=bad_bytecode)
    with pytest.raises(DeployError, match="constructor_args"):
        legacy_tx(constructor_args="deadbeef")
    with pytest.raises(DeployError, match="value"):
        legacy_tx(value=-1)
    with pytest.raises(DeployError, match="gas_limit"):
        legacy_tx(gas_limit=0)
    with pytest.raises(DeployError, match="nonce"):
        legacy_tx(nonce=-1)
    with pytest.raises(DeployError, match="nonce"):
        legacy_tx(nonce=True)
    with pytest.raises(DeployError, match="gas_price"):
        legacy_tx(gas_price=-1)


def test_build_requires_exactly_one_fee_style():
    with pytest.raises(DeployError, match="exactly one fee style"):
        build_deployment_tx(deployer=ADDR, bytecode=BYTECODE, gas_limit=100000, nonce=0)
    with pytest.raises(DeployError, match="exactly one fee style"):
        build_deployment_tx(deployer=ADDR, bytecode=BYTECODE, gas_limit=100000,
                            gas_price=10**9, max_fee_per_gas=10**9,
                            max_priority_fee_per_gas=10**9, nonce=0)
    with pytest.raises(DeployError, match="max_priority_fee_per_gas"):
        build_deployment_tx(deployer=ADDR, bytecode=BYTECODE, gas_limit=100000,
                            max_fee_per_gas=10**9, nonce=0)


def test_deploy_happy_path():
    client = FakeClient({"eth_chainId": SEPOLIA_HEX, "eth_sendTransaction": TX_HASH})
    deployer = SepoliaDeployer(client)
    assert deployer.deploy(legacy_tx()) == TX_HASH
    assert client.methods_called() == ["eth_chainId", "eth_sendTransaction"]
    sent = json.loads(client.transport.calls[1][1].decode("utf-8"))
    assert sent["params"][0]["from"] == ADDR
    assert sent["params"][0]["chainId"] == SEPOLIA_HEX


def test_deploy_refuses_mainnet_endpoint():
    client = FakeClient({"eth_chainId": "0x1", "eth_sendTransaction": TX_HASH})
    deployer = SepoliaDeployer(client)
    with pytest.raises(DeployError, match="not Sepolia"):
        deployer.deploy(legacy_tx())
    assert client.methods_called() == ["eth_chainId"]


def test_deploy_refuses_wrong_tx_chain():
    client = FakeClient({"eth_chainId": SEPOLIA_HEX, "eth_sendTransaction": TX_HASH})
    deployer = SepoliaDeployer(client)
    tx = legacy_tx()
    tx["chainId"] = "0x1"
    with pytest.raises(DeployError, match="chainId is not Sepolia"):
        deployer.deploy(tx)
    assert client.methods_called() == ["eth_chainId"]


def test_deploy_rejects_bad_tx_hash():
    client = FakeClient({"eth_chainId": SEPOLIA_HEX, "eth_sendTransaction": "nope"})
    deployer = SepoliaDeployer(client)
    with pytest.raises(DeployError, match="unexpected transaction hash"):
        deployer.deploy(legacy_tx())


def test_send_raw_transaction():
    client = FakeClient({"eth_chainId": SEPOLIA_HEX, "eth_sendRawTransaction": TX_HASH})
    deployer = SepoliaDeployer(client)
    assert deployer.send_raw_transaction("0x02f801") == TX_HASH
    assert client.methods_called() == ["eth_chainId", "eth_sendRawTransaction"]


def test_send_raw_transaction_refuses_mainnet():
    client = FakeClient({"eth_chainId": "0x1", "eth_sendRawTransaction": TX_HASH})
    deployer = SepoliaDeployer(client)
    with pytest.raises(DeployError, match="not Sepolia"):
        deployer.send_raw_transaction("0x02f801")
    assert client.methods_called() == ["eth_chainId"]


def test_send_raw_transaction_validates_input():
    client = FakeClient({"eth_chainId": SEPOLIA_HEX, "eth_sendRawTransaction": TX_HASH})
    deployer = SepoliaDeployer(client)
    with pytest.raises(DeployError, match="signed_tx"):
        deployer.send_raw_transaction("02f801")


def test_get_receipt():
    receipt = {"transactionHash": TX_HASH, "contractAddress": CONTRACT,
               "status": "0x1", "blockNumber": "0x10"}
    client = FakeClient({"eth_getTransactionReceipt": receipt})
    deployer = SepoliaDeployer(client)
    assert deployer.get_receipt(TX_HASH) == receipt


def test_get_receipt_pending_is_none():
    client = FakeClient({"eth_getTransactionReceipt": None})
    deployer = SepoliaDeployer(client)
    assert deployer.get_receipt(TX_HASH) is None


def test_get_receipt_validates():
    client = FakeClient({"eth_getTransactionReceipt": {"contractAddress": "bogus"}})
    deployer = SepoliaDeployer(client)
    with pytest.raises(DeployError, match="contractAddress"):
        deployer.get_receipt(TX_HASH)
    with pytest.raises(DeployError, match="invalid transaction hash"):
        deployer.get_receipt("xyz")


def test_deployer_requires_callable_client():
    with pytest.raises(DeployError, match="call"):
        SepoliaDeployer(object())


def test_is_valid_tx_hash():
    assert is_valid_tx_hash(TX_HASH) is True
    assert is_valid_tx_hash("ff" * 32) is False
    assert is_valid_tx_hash("0x" + "ff" * 31) is False
    assert is_valid_tx_hash("0x" + "zz" * 32) is False
