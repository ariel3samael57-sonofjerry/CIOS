"""Borg end-to-end test: sensor to Tangle (job #436).

A simulated sensor publishes signed readings through the real
borg.iota.tangle client (in-memory testnet endpoint); the test verifies
they land intact, in order, and verifiable. Offline only: no network,
no real Tangle, no keys.
"""

import hashlib
import hmac
import json
import unittest

from borg.iota.tangle import TangleClient, MockEndpoint

TEST_KEY = b"borg-test-key"


def read_sensor(sensor_id, seq):
    """Simulated sensor: deterministic reading, no hardware."""
    return {"sensor": sensor_id, "seq": seq, "temp_c": 20.0 + seq, "humidity": 45 + seq}


def sign_reading(reading, key=TEST_KEY):
    payload = json.dumps(reading, sort_keys=True)
    sig = hmac.new(key, payload.encode(), hashlib.sha256).hexdigest()
    return {"payload": payload, "signature": sig}


def verify_signed(envelope, key=TEST_KEY):
    expect = hmac.new(key, envelope["payload"].encode(), hashlib.sha256).hexdigest()
    return hmac.compare_digest(expect, envelope["signature"])


def sensor_to_tangle(sensor_id, readings, client):
    """Publish each signed reading; return message ids in order."""
    return [client.submit_message(sign_reading(r), index=sensor_id)["message_id"]
            for r in readings]


class TestSensorToTangle(unittest.TestCase):
    def test_end_to_end(self):
        client = TangleClient(MockEndpoint())
        readings = [read_sensor("sensor-1", seq) for seq in range(3)]
        msg_ids = sensor_to_tangle("sensor-1", readings, client)
        self.assertEqual(len(msg_ids), 3)
        self.assertEqual(len(set(msg_ids)), 3)
        for msg_id, reading in zip(msg_ids, readings):
            back = client.read_message(msg_id)
            self.assertEqual(back["index"], "sensor-1")
            envelope = back["data"]
            self.assertTrue(verify_signed(envelope))
            self.assertEqual(json.loads(envelope["payload"]), reading)

    def test_tampered_payload_fails_verification(self):
        envelope = sign_reading(read_sensor("sensor-1", 0))
        envelope["payload"] = json.dumps(read_sensor("sensor-1", 99), sort_keys=True)
        self.assertFalse(verify_signed(envelope))


if __name__ == "__main__":
    unittest.main()
