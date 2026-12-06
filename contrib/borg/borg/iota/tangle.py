"""Borg IOTA Tangle client (testnet only, mocked endpoint).

Stub implementation for CIOS queue job #430. Submits and reads
messages on the IOTA Tangle. Testnet/paper only: the default
endpoint is an in-memory mock, mainnet is refused, and no real
wallets or value ever touch this module. A real HTTP transport
replaces MockEndpoint when the IOTA client library lands.
"""

import hashlib
import json

TESTNET_ENDPOINTS = ("https://api.testnet.shimmer.network", "mock://tangle-testnet")


class MockEndpoint:
    """In-memory stand-in for a testnet Tangle node (tests only)."""

    def __init__(self):
        self.messages = {}

    def post_message(self, payload):
        message_id = hashlib.sha256(
            json.dumps(payload, sort_keys=True).encode()).hexdigest()
        self.messages[message_id] = payload
        return message_id

    def get_message(self, message_id):
        return self.messages.get(message_id)


class TangleClient:
    """Minimal Tangle client.

    `endpoint` is a MockEndpoint, or a testnet URL string (still
    served by the mock until a real transport lands).
    """

    def __init__(self, endpoint=None, network="testnet"):
        if network != "testnet":
            raise ValueError(
                "Borg Tangle client is testnet-only; refusing network=%r" % network)
        if endpoint is None:
            endpoint = MockEndpoint()
        if isinstance(endpoint, str):
            if "mainnet" in endpoint or not endpoint.startswith(
                    ("https://api.testnet.", "mock://")):
                raise ValueError("refusing non-testnet endpoint: %r" % endpoint)
            endpoint = MockEndpoint()  # real HTTP transport lands later
        self.endpoint = endpoint
        self.network = network

    def submit_message(self, payload, index=""):
        """Submit a message; returns its id, index and network."""
        message_id = self.endpoint.post_message({"index": index, "data": payload})
        return {"message_id": message_id, "index": index, "network": self.network}

    def read_message(self, message_id):
        """Read a message by id; raises KeyError when unknown."""
        payload = self.endpoint.get_message(message_id)
        if payload is None:
            raise KeyError("unknown message_id: %s" % message_id)
        return payload


if __name__ == "__main__":
    client = TangleClient()
    sent = client.submit_message({"sensor": "temp-01", "celsius": 21.5},
                                 index="borg-demo")
    assert client.read_message(sent["message_id"])["data"]["celsius"] == 21.5
    try:
        client.read_message("0" * 64)
    except KeyError:
        pass
    else:
        raise AssertionError("unknown message_id must raise KeyError")
    try:
        TangleClient(network="mainnet")
    except ValueError:
        pass
    else:
        raise AssertionError("mainnet must be refused")
    print("tangle demo ok:", sent["message_id"][:16])
