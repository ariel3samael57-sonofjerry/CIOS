"""Borg MQTT transport (job #426).

Publish/subscribe transport with an injected client interface, so
tests run offline against a fake broker and real hardware swaps in a
real client later. The client interface is duck-typed -- any object
with ``connect()`` / ``disconnect()`` / ``publish(topic, payload)`` /
``subscribe(topic, callback)`` / ``unsubscribe(topic)`` works (e.g. a
thin wrapper around paho-mqtt when that dependency lands).

No network is touched unless a real client is injected. Paper/testnet
only; no secrets.
"""

__all__ = ["MqttError", "MqttTransport", "FakeBroker", "FakeMqttClient",
           "topic_matches"]


class MqttError(Exception):
    """MQTT transport error (not connected, bad topic, ...)."""


def topic_matches(pattern, topic):
    """MQTT topic matching: ``+`` one level, ``#`` rest (must be last)."""
    plevels = pattern.split("/")
    tlevels = topic.split("/")
    for i, level in enumerate(plevels):
        if level == "#":
            return i == len(plevels) - 1
        if i >= len(tlevels):
            return False
        if level != "+" and level != tlevels[i]:
            return False
    return len(plevels) == len(tlevels)


class FakeBroker:
    """In-memory broker: synchronous delivery, keeps a published log."""

    def __init__(self):
        self.subscribers = []  # [(pattern, callback)]
        self.published = []  # [(topic, payload)]

    def subscribe(self, pattern, callback):
        self.subscribers.append((pattern, callback))

    def unsubscribe(self, pattern, callback=None):
        self.subscribers = [
            (p, cb) for (p, cb) in self.subscribers
            if p != pattern or (callback is not None and cb is not callback)]

    def publish(self, topic, payload):
        self.published.append((topic, payload))
        for pattern, callback in list(self.subscribers):
            if topic_matches(pattern, topic):
                callback(topic, payload)


class FakeMqttClient:
    """Offline stand-in for a real MQTT client (tests only)."""

    def __init__(self, broker=None):
        self.broker = broker if broker is not None else FakeBroker()
        self.connected = False

    def connect(self):
        self.connected = True

    def disconnect(self):
        self.connected = False

    def _require_connected(self):
        if not self.connected:
            raise MqttError("MQTT client is not connected")

    def publish(self, topic, payload, qos=0, retain=False):
        self._require_connected()
        self.broker.publish(topic, payload)

    def subscribe(self, topic, callback):
        self._require_connected()
        self.broker.subscribe(topic, callback)

    def unsubscribe(self, topic):
        self._require_connected()
        self.broker.unsubscribe(topic)


class MqttTransport:
    """Publish/subscribe over an injected client (fake by default)."""

    def __init__(self, client=None):
        # Default is the offline fake; inject a real client for hardware.
        self.client = client if client is not None else FakeMqttClient()

    def connect(self):
        self.client.connect()

    def disconnect(self):
        self.client.disconnect()

    @property
    def connected(self):
        return getattr(self.client, "connected", True)

    def publish(self, topic, payload, qos=0, retain=False):
        """Publish ``payload`` (str/bytes) to ``topic``."""
        if not topic or "#" in topic or "+" in topic:
            raise MqttError("invalid publish topic: %r" % topic)
        self.client.publish(topic, payload, qos=qos, retain=retain)

    def subscribe(self, topic, callback):
        """Call ``callback(topic, payload)`` for each matching message."""
        self.client.subscribe(topic, callback)

    def unsubscribe(self, topic):
        self.client.unsubscribe(topic)
