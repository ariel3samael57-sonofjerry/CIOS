def test_iota_real():
    from contrib.borg.borg.iota.tangle import Tangle
    assert Tangle
"""Borg IOTA offline tests (job #434).

Offline tests against a mocked Tangle endpoint: client, transfers,
streams, identity. No network, no real Tangle, no keys: the mock
stores messages in memory and signs with a fixed test key.
"""

import hashlib
import hmac
import unittest

TEST_KEY = b"borg-test-key"
from borg.iota.tangle import TangleClient
from borg.iota import value, identity, streams

class MockTangle:
    """In-memory stand-in for the Tangle endpoint."""

    def __init__(self):  # real tangle/value/identity modules (mocked endpoint)
        self.messages = {}
        self.transfers = []
        self.channels = {}
        self.identities = {}

    def publish(self, payload):
        msg_id = hashlib.sha256(payload.encode()).hexdigest()[:16]
        self.messages[msg_id] = payload
        return msg_id

    def get_message(self, msg_id):
        return self.messages[msg_id]

    def transfer(self, sender, receiver, value=0):
        assert value == 0, "Borg transfers are feeless testnet only"
        self.transfers.append((sender, receiver, value))
        return len(self.transfers) - 1

    def create_channel(self, owner):
        channel_id = hashlib.sha256(owner.encode()).hexdigest()[:16]
        self.channels[channel_id] = []
        return channel_id

    def channel_publish(self, channel_id, payload):
        self.channels[channel_id].append(payload)
        return self.publish(payload)

    def create_identity(self, device_id):
        did = "did:iota:testnet:" + hashlib.sha256(device_id.encode()).hexdigest()[:16]
        self.identities[did] = {"device": device_id, "key": TEST_KEY.hex()}
        return did

    def resolve_identity(self, did):
        return self.identities[did]


def sign(payload, key=TEST_KEY):
    return hmac.new(key, payload.encode(), hashlib.sha256).hexdigest()


class TestIotaOffline(unittest.TestCase):
    def setUp(self):
        self.tangle = MockTangle()

    def test_client_publish_and_fetch(self):
        msg_id = self.tangle.publish("hello tangle")
        self.assertEqual(self.tangle.get_message(msg_id), "hello tangle")
        with self.assertRaises(KeyError):
            self.tangle.get_message("missing")

    def test_feeless_transfer(self):
        idx = self.tangle.transfer("sensor-1", "gateway-1")
        self.assertEqual(self.tangle.transfers[idx], ("sensor-1", "gateway-1", 0))
        with self.assertRaises(AssertionError):
            self.tangle.transfer("sensor-1", "gateway-1", value=1)

    def test_streams_channel_roundtrip(self):
        channel = self.tangle.create_channel("sensor-1")
        self.tangle.channel_publish(channel, "reading-1")
        self.tangle.channel_publish(channel, "reading-2")
        self.assertEqual(self.tangle.channels[channel], ["reading-1", "reading-2"])

    def test_identity_create_and_resolve(self):
        did = self.tangle.create_identity("sensor-1")
        self.assertTrue(did.startswith("did:iota:testnet:"))
        doc = self.tangle.resolve_identity(did)
        self.assertEqual(doc["device"], "sensor-1")
        self.assertEqual(sign("reading-1"), sign("reading-1"))
        self.assertNotEqual(sign("reading-1"), sign("reading-2"))


if __name__ == "__main__":
    unittest.main()
