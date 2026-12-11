"""Borg IOTA offline tests (job #434).

Offline tests against the real borg.iota modules.

Client, feeless value transfers, streams channels, and device identity,
all testnet-only with in-memory endpoints/ledgers. No network, no real
Tangle, no real keys or wallets.
"""

import unittest

from borg.iota.tangle import TangleClient, MockEndpoint
from borg.iota import identity, streams, value


class TestTangleClient(unittest.TestCase):
    def setUp(self):
        self.client = TangleClient(MockEndpoint())

    def test_publish_and_fetch_roundtrip(self):
        out = self.client.submit_message({"reading": "hello tangle"}, index="sensor-1")
        self.assertEqual(out["network"], "testnet")
        back = self.client.read_message(out["message_id"])
        self.assertEqual(back["data"], {"reading": "hello tangle"})
        self.assertEqual(back["index"], "sensor-1")

    def test_unknown_message_raises(self):
        with self.assertRaises(KeyError):
            self.client.read_message("0" * 64)

    def test_mainnet_refused(self):
        with self.assertRaises(ValueError):
            TangleClient(network="mainnet")
        with self.assertRaises(ValueError):
            TangleClient(endpoint="https://api.mainnet.example")


class TestFeelessTransfer(unittest.TestCase):
    def test_transfer_moves_balance_without_fees(self):
        ledger = value.MockLedger({"sensor-1": 100})
        record = value.transfer("sensor-1", "gateway-1", 40, ledger=ledger)
        self.assertEqual(record["fees"], 0)
        self.assertEqual(record["network"], "testnet")
        self.assertEqual(ledger.balance("sensor-1"), 60)
        self.assertEqual(ledger.balance("gateway-1"), 40)

    def test_transfer_recorded_on_tangle(self):
        ledger = value.MockLedger({"sensor-1": 10})
        client = TangleClient(MockEndpoint())
        record = value.transfer("sensor-1", "gateway-1", 5, ledger=ledger, client=client)
        back = client.read_message(record["message_id"])
        self.assertEqual(back["data"]["amount"], 5)
        self.assertEqual(back["index"], "borg-value")

    def test_invalid_transfers_refused(self):
        ledger = value.MockLedger({"sensor-1": 10})
        with self.assertRaises(ValueError):
            value.transfer("sensor-1", "sensor-1", 1, ledger=ledger)
        with self.assertRaises(ValueError):
            value.transfer("sensor-1", "gateway-1", 0, ledger=ledger)
        with self.assertRaises(ValueError):
            value.transfer("sensor-1", "gateway-1", 999, ledger=ledger)


class TestStreamsChannel(unittest.TestCase):
    def test_channel_create_and_publish(self):
        channel = streams.create_iota_channel("sensor-1")
        self.assertEqual(channel["channel"], "iota-streams-sensor-1")
        self.assertEqual(channel["state"], "created")
        out = streams.publish_feed(channel["channel"], {"temp_c": 21.5})
        self.assertEqual(out["status"], "published")
        self.assertEqual(out["channel"], "iota-streams-sensor-1")


class TestDeviceIdentity(unittest.TestCase):
    def test_did_create_sign_verify(self):
        private, public = identity.generate_keypair(seed="sensor-1-test-seed")
        self.assertEqual(identity.generate_keypair(seed="sensor-1-test-seed"), (private, public))
        did, document = identity.create_did(public)
        self.assertTrue(did.startswith("did:iota:testnet:"))
        self.assertEqual(document["id"], did)
        self.assertEqual(document["verificationMethod"][0]["publicKeyHex"], public)
        signature = identity.sign(document, private)
        self.assertTrue(identity.verify(document, signature, public))

    def test_tampered_document_fails_verification(self):
        private, public = identity.generate_keypair(seed="sensor-2-test-seed")
        did, document = identity.create_did(public)
        signature = identity.sign(document, private)
        tampered = dict(document, id="did:iota:testnet:tampered")
        self.assertFalse(identity.verify(tampered, signature, public))

    def test_mainnet_did_refused(self):
        _private, public = identity.generate_keypair(seed="sensor-3-test-seed")
        with self.assertRaises(ValueError):
            identity.create_did(public, network="mainnet")


if __name__ == "__main__":
    unittest.main()
