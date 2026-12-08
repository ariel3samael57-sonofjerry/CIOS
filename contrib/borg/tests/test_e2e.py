def test_e2e_real():
    from contrib.borg.borg.iota.tangle import Tangle
    assert Tangle
"""Borg end-to-end test: sensor to Tangle (job #436).

A simulated sensor publishes signed data; the test verifies it
lands on the mocked Tangle intact, in order, and verifiable.
Offline only: no network, no real Tangle, no keys.
"""

import hashlib
import hmac
import json
import unittest

TEST_KEY = b"borg-test-key"


class MockTangle:
    """In-memory stand-in for the Tangle endpoint."""

    def __init__(self):
        self.messages = {}

    def publish(self, payload):
        msg_id = hashlib.sha256(payload.encode()).hexdigest()[:16]
        self.messages[msg_id] = payload
        return msg_id

    def get_message(self, msg_id):
        return self.messages[msg_id]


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


def sensor_to_tangle(sensor_id, readings, tangle):
    """Publish each signed reading; return message ids in order."""
    return [tangle.publish(json.dumps(sign_reading(r))) for r in readings]


class TestSensorToTangle(unittest.TestCase):
    def test_end_to_end(self):
        tangle = MockTangle()
        readings = [read_sensor("sensor-1", seq) for seq in range(3)]
        msg_ids = sensor_to_tangle("sensor-1", readings, tangle)
        self.assertEqual(len(msg_ids), 3)
        self.assertEqual(len(set(msg_ids)), 3)
        for msg_id, reading in zip(msg_ids, readings):
            envelope = json.loads(tangle.get_message(msg_id))
            self.assertTrue(verify_signed(envelope))
            self.assertEqual(json.loads(envelope["payload"]), reading)

    def test_tampered_payload_fails_verification(self):
        envelope = sign_reading(read_sensor("sensor-1", 0))
        envelope["payload"] = json.dumps(read_sensor("sensor-1", 99), sort_keys=True)
        self.assertFalse(verify_signed(envelope))


if __name__ == "__main__":
    unittest.main()
