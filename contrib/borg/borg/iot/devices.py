"""Borg device abstraction: sensors and actuators (job #425).

Sensor reads, actuator writes, and a device registry. Simulated
devices back tests; real hardware arrives via an injected transport
(duck-typed: ``read(name)`` / ``write(name, value)``) -- the registry
never touches hardware itself.

The registry doubles as the interpreter's IoT runtime: it exposes
``has_device`` / ``call_device`` / ``declare_device``, so a Borg
``device temp: sensor`` declaration followed by ``temp()`` reads the
sensor. Paper/testnet only; no secrets.
"""

__all__ = ["DeviceError", "Sensor", "Actuator", "SimulatedSensor",
           "DeviceRegistry", "create_simulated_device"]


class DeviceError(Exception):
    """Unknown device, wrong kind, or a failed read/write."""


class Sensor:
    """A readable device. ``transport`` (optional) performs the real read."""

    kind = "sensor"

    def __init__(self, name, transport=None):
        self.name = name
        self.transport = transport
        self.last_read = None

    def read(self):
        if self.transport is not None:
            value = self.transport.read(self.name)
        else:
            value = self._default_read()
        self.last_read = value
        return value

    def _default_read(self):
        return None  # no hardware attached; subclasses simulate


class SimulatedSensor(Sensor):
    """Sensor returning canned values (cycles a list, or calls a function)."""

    def __init__(self, name, values=None, value_fn=None):
        super().__init__(name)
        self.values = list(values) if values is not None else [0]
        self.value_fn = value_fn
        self._index = 0

    def _default_read(self):
        if self.value_fn is not None:
            return self.value_fn()
        value = self.values[self._index % len(self.values)]
        self._index += 1
        return value


class Actuator:
    """A writable device. ``transport`` (optional) performs the real write."""

    kind = "actuator"

    def __init__(self, name, transport=None):
        self.name = name
        self.transport = transport
        self.last_written = None
        self.history = []

    def write(self, value):
        if self.transport is not None:
            self.transport.write(self.name, value)
        self.last_written = value
        self.history.append(value)
        return value


def create_simulated_device(name, kind, values=None):
    """Build a simulated device: ``kind`` is "sensor" or "actuator"."""
    if kind == "sensor":
        return SimulatedSensor(name, values=values)
    if kind == "actuator":
        return Actuator(name)
    raise DeviceError("unknown device kind: %r" % kind)


class DeviceRegistry:
    """Named collection of devices; the interpreter's IoT runtime."""

    def __init__(self):
        self._devices = {}

    def register(self, device):
        self._devices[device.name] = device
        return device

    def unregister(self, name):
        if name not in self._devices:
            raise DeviceError("unknown device: %r" % name)
        del self._devices[name]

    def get(self, name):
        try:
            return self._devices[name]
        except KeyError:
            raise DeviceError("unknown device: %r" % name)

    def has_device(self, name):
        return name in self._devices

    def devices(self):
        return list(self._devices.values())

    def read(self, name):
        device = self.get(name)
        if not isinstance(device, Sensor):
            raise DeviceError("device %r is not a sensor" % name)
        return device.read()

    def write(self, name, value):
        device = self.get(name)
        if not isinstance(device, Actuator):
            raise DeviceError("device %r is not an actuator" % name)
        return device.write(value)

    # -- interpreter runtime protocol ---------------------------------
    def declare_device(self, name, kind):
        """Create a simulated device for a Borg ``device name: kind`` decl."""
        if name not in self._devices:
            self.register(create_simulated_device(name, kind))
        return self._devices[name]

    def call_device(self, name, *args):
        """``temp()`` reads a sensor; ``relay(1)`` writes an actuator."""
        device = self.get(name)
        if isinstance(device, Sensor):
            return device.read()
        if isinstance(device, Actuator):
            if len(args) != 1:
                raise DeviceError("actuator %r takes exactly 1 argument" % name)
            return device.write(args[0])
        raise DeviceError("device %r is neither sensor nor actuator" % name)
