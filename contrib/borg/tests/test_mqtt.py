"""Tests for the Borg MQTT transport (job #426)."""
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from borg.iot.mqtt import (  # noqa: E402
    FakeBroker, FakeMqttClient, MqttError, MqttTransport, topic_matches,
)


def test_topic_matches():
    assert topic_matches("sensors/temp", "sensors/temp")
    assert not topic_matches("sensors/temp", "sensors/humidity")
    assert topic_matches("sensors/+", "sensors/temp")
    assert not topic_matches("sensors/+", "sensors/temp/extra")
    assert topic_matches("sensors/#", "sensors/temp/extra")
    assert topic_matches("#", "anything/at/all")
    assert not topic_matches("sensors/#/x", "sensors/a")  # # must be last


def test_publish_subscribe_roundtrip_offline():
    transport = MqttTransport()
    received = []
    transport.connect()
    transport.subscribe("sensors/temp", lambda t, p: received.append((t, p)))
    transport.publish("sensors/temp", "21.5")
    assert received == [("sensors/temp", "21.5")]
    # Fake broker keeps a log of everything published.
    assert transport.client.broker.published == [("sensors/temp", "21.5")]


def test_wildcard_subscription():
    transport = MqttTransport()
    received = []
    transport.connect()
    transport.subscribe("sensors/#", lambda t, p: received.append(t))
    transport.publish("sensors/temp", "21.5")
    transport.publish("sensors/humidity", "40")
    transport.publish("other/topic", "x")
    assert received == ["sensors/temp", "sensors/humidity"]


def test_unsubscribe_stops_delivery():
    transport = MqttTransport()
    received = []
    transport.connect()
    transport.subscribe("sensors/temp", lambda t, p: received.append(p))
    transport.publish("sensors/temp", "1")
    transport.unsubscribe("sensors/temp")
    transport.publish("sensors/temp", "2")
    assert received == ["1"]


def test_publish_before_connect_raises():
    transport = MqttTransport()
    with pytest.raises(MqttError):
        transport.publish("sensors/temp", "21.5")


def test_publish_rejects_wildcard_topic():
    transport = MqttTransport()
    transport.connect()
    with pytest.raises(MqttError):
        transport.publish("sensors/+", "21.5")


def test_injected_client_is_used():
    broker = FakeBroker()
    client = FakeMqttClient(broker=broker)
    transport = MqttTransport(client=client)
    seen = []
    transport.connect()
    transport.subscribe("a/b", lambda t, p: seen.append(p))
    transport.publish("a/b", "hello")
    assert seen == ["hello"]
    assert broker.published == [("a/b", "hello")]
