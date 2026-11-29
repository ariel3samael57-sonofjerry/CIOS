"""Sepolia deployment tooling for Skynet (stdlib only).

Builds contract-deployment transactions and submits them through an
injected JSON-RPC client. Sepolia testnet only: every submit first asks
the endpoint for its chain id (`eth_chainId`) and refuses anything that
is not Sepolia (11155111) — mainnet (1) included. There is no signing
here and no key handling anywhere in this module: `deploy()` sends an
unsigned transaction object (the node must hold the ephemeral test
account), and `send_raw_transaction()` submits a transaction the caller
signed elsewhere. Ephemeral test keys live in host code only, chmod 600,
never committed; faucet funding is manual.

The client is injected (a `JsonRpcClient`, or any object with a
`call(method, params)` method), so tests run mocked offline and this
module never imports a network library — the Skynet interpreter tree
stays network-free (see tests/test_examples.py::test_interpreter_is_stdlib_only).
"""

from __future__ import annotations

from typing import Any, Dict, Optional

from skynet.web3.rpc import RpcError, hex_to_int, is_valid_address

SEPOLIA_CHAIN_ID = 11155111
MAINNET_CHAIN_ID = 1

_HEX_DIGITS = frozenset("0123456789abcdefABCDEF")


class DeployError(Exception):
    """Raised when a deployment is refused or malformed."""


def is_sepolia_chain_id(chain_id) -> bool:
    """True only for the Sepolia chain id (11155111, as a real int)."""
    return isinstance(chain_id, int) and not isinstance(chain_id, bool) \
        and chain_id == SEPOLIA_CHAIN_ID


def _is_int(value) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _is_hex_data(value: str) -> bool:
    if not isinstance(value, str) or not value.startswith(("0x", "0X")):
        return False
    body = value[2:]
    return len(body) % 2 == 0 and all(c in _HEX_DIGITS for c in body)


def _hex(value: int) -> str:
    return "0x%x" % value


def build_deployment_tx(*, deployer: str, bytecode: str, constructor_args: str = "",
                        value: int = 0, gas_limit: int, gas_price: Optional[int] = None,
                        max_fee_per_gas: Optional[int] = None,
                        max_priority_fee_per_gas: Optional[int] = None,
                        nonce: int, chain_id: int = SEPOLIA_CHAIN_ID) -> Dict[str, Any]:
    """Build an unsigned deployment transaction dict (eth_sendTransaction shape).

    Fee style is either legacy (`gas_price`) or EIP-1559
    (`max_fee_per_gas` + `max_priority_fee_per_gas`) — exactly one style.
    `bytecode` is the compiled contract creation code; `constructor_args`
    is the ABI-encoded constructor arguments (may be empty).
    """
    if not is_sepolia_chain_id(chain_id):
        raise DeployError(
            "refusing chain id %r: only Sepolia (%d) is supported, never mainnet"
            % (chain_id, SEPOLIA_CHAIN_ID))
    if not is_valid_address(deployer):
        raise DeployError("invalid deployer address: %r" % (deployer,))
    if not _is_hex_data(bytecode) or len(bytecode) <= 2:
        raise DeployError("bytecode must be a non-empty 0x-prefixed hex string")
    if constructor_args in ("", "0x", "0X"):
        args = ""
    elif _is_hex_data(constructor_args):
        args = constructor_args[2:]
    else:
        raise DeployError("constructor_args must be a 0x-prefixed hex string")
    if not _is_int(value) or value < 0:
        raise DeployError("value must be a non-negative int")
    if not _is_int(gas_limit) or gas_limit <= 0:
        raise DeployError("gas_limit must be a positive int")
    if not _is_int(nonce) or nonce < 0:
        raise DeployError("nonce must be a non-negative int")
    legacy = gas_price is not None
    eip1559 = max_fee_per_gas is not None or max_priority_fee_per_gas is not None
    if legacy == eip1559:
        raise DeployError(
            "exactly one fee style is required: gas_price (legacy) or "
            "max_fee_per_gas + max_priority_fee_per_gas (EIP-1559)")
    tx: Dict[str, Any] = {
        "from": deployer,
        "data": bytecode + args,
        "value": _hex(value),
        "gas": _hex(gas_limit),
        "chainId": _hex(chain_id),
        "nonce": _hex(nonce),
    }
    if legacy:
        if not _is_int(gas_price) or gas_price < 0:
            raise DeployError("gas_price must be a non-negative int")
        tx["gasPrice"] = _hex(gas_price)
    else:
        if not _is_int(max_fee_per_gas) or max_fee_per_gas < 0:
            raise DeployError("max_fee_per_gas must be a non-negative int")
        if not _is_int(max_priority_fee_per_gas) or max_priority_fee_per_gas < 0:
            raise DeployError("max_priority_fee_per_gas must be a non-negative int")
        tx["maxFeePerGas"] = _hex(max_fee_per_gas)
        tx["maxPriorityFeePerGas"] = _hex(max_priority_fee_per_gas)
    return tx


def is_valid_tx_hash(value: str) -> bool:
    """True if `value` looks like a transaction hash (0x + 64 hex chars)."""
    return (isinstance(value, str) and len(value) == 66
            and value.startswith(("0x", "0X"))
            and all(c in _HEX_DIGITS for c in value[2:]))


class SepoliaDeployer:
    """Submits deployment transactions to a Sepolia endpoint, guarded."""

    def __init__(self, client) -> None:
        if not hasattr(client, "call") or not callable(client.call):
            raise DeployError("client must expose a call(method, params) method")
        self.client = client

    def _check_chain_id(self) -> None:
        """Ask the endpoint its chain id; refuse anything but Sepolia."""
        try:
            chain_id = hex_to_int(self.client.call("eth_chainId"))
        except RpcError:
            raise
        except Exception as exc:
            raise DeployError("could not read chain id: %s" % (exc,))
        if not is_sepolia_chain_id(chain_id):
            raise DeployError(
                "refusing chain id %d: endpoint is not Sepolia (%d), never mainnet"
                % (chain_id, SEPOLIA_CHAIN_ID))

    def deploy(self, tx: Dict[str, Any]) -> str:
        """Submit an unsigned deployment tx (built by `build_deployment_tx`).

        Returns the transaction hash. The endpoint's chain id is verified
        first, and the tx's own chainId must be Sepolia too.
        """
        self._check_chain_id()
        chain_id = tx.get("chainId")
        try:
            tx_chain = hex_to_int(chain_id) if isinstance(chain_id, str) else None
        except RpcError:
            tx_chain = None
        if tx_chain != SEPOLIA_CHAIN_ID:
            raise DeployError("deployment tx chainId is not Sepolia")
        tx_hash = self.client.call("eth_sendTransaction", [tx])
        if not is_valid_tx_hash(tx_hash):
            raise DeployError("unexpected transaction hash: %r" % (tx_hash,))
        return tx_hash

    def send_raw_transaction(self, signed_tx: str) -> str:
        """Submit a pre-signed raw transaction (0x hex) to Sepolia.

        The caller signs elsewhere; this module never sees a key.
        Returns the transaction hash.
        """
        self._check_chain_id()
        if not _is_hex_data(signed_tx) or len(signed_tx) <= 2:
            raise DeployError("signed_tx must be a non-empty 0x-prefixed hex string")
        tx_hash = self.client.call("eth_sendRawTransaction", [signed_tx])
        if not is_valid_tx_hash(tx_hash):
            raise DeployError("unexpected transaction hash: %r" % (tx_hash,))
        return tx_hash

    def get_receipt(self, tx_hash: str) -> Optional[Dict[str, Any]]:
        """Transaction receipt (eth_getTransactionReceipt); None if pending.

        A mined receipt's contractAddress, when present, must be a valid
        address.
        """
        if not is_valid_tx_hash(tx_hash):
            raise DeployError("invalid transaction hash: %r" % (tx_hash,))
        receipt = self.client.call("eth_getTransactionReceipt", [tx_hash])
        if receipt is None:
            return None
        if not isinstance(receipt, dict):
            raise DeployError("unexpected receipt payload: %r" % (receipt,))
        address = receipt.get("contractAddress")
        if address is not None and not is_valid_address(address):
            raise DeployError("unexpected contractAddress in receipt: %r" % (address,))
        return receipt
