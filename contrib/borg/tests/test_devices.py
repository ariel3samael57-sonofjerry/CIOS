"""Tests for the Borg device abstraction (job #425)."""
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from borg.iot.devices import (  # noqa: E402
    Actuator, DeviceError, DeviceRegistry, Sensor, SimulatedSensor,
    create_simulated_device,
)


def test_simulated_sensor_cycles_values():
    sensor = SimulatedSensor("temp", values=[21.5, 22.0])
    assert sensor.read() == 21.5
    assert sensor.read() == 22.0
    assert sensor.read() == 21.5  # cycles
    assert sensor.last_read == 21.5


def test_simulated_sensor_with_function():
    sensor = SimulatedSensor("ticks", value_fn=lambda: 7)
    assert sensor.read() == 7


def test_actuator_records_writes():
    actuator = Actuator("relay")
    actuator.write(1)
    actuator.write(0)
    assert actuator.last_written == 0
    assert actuator.history == [1, 0]


def test_registry_read_write_and_errors():
    registry = DeviceRegistry()
    registry.register(SimulatedSensor("temp", values=[20.0]))
    registry.register(Actuator("relay"))
    assert registry.read("temp") == 20.0
    assert registry.write("relay", 1) == 1
    with pytest.raises(DeviceError):
        registry.read("relay")  # actuator is not a sensor
    with pytest.raises(DeviceError):
        registry.write("temp", 1)  # sensor is not an actuator
    with pytest.raises(DeviceError):
        registry.read("ghost")  # unknown device


def test_registry_is_interpreter_runtime():
    registry = DeviceRegistry()
    registry.declare_device("temp", "sensor")
    registry.declare_device("relay", "actuator")
    assert registry.has_device("temp")
    assert registry.call_device("temp") == 0  # default simulated value
    assert registry.call_device("relay", 1) == 1
    with pytest.raises(DeviceError):
        registry.call_device("relay")  # actuator needs exactly 1 arg


def test_injected_transport_is_used():
    calls = {}

    class FakeTransport:
        def read(self, name):
            calls["read"] = name
            return 99
        def write(self, name, value):
            calls["write"] = (name, value)

    registry = DeviceRegistry()
    registry.register(Sensor("adc", transport=FakeTransport()))
    registry.register(Actuator("pump", transport=FakeTransport()))
    assert registry.read("adc") == 99
    registry.write("pump", 3)
    assert calls == {"read": "adc", "write": ("pump", 3)}


def test_create_simulated_device_rejects_bad_kind():
    with pytest.raises(DeviceError):
        create_simulated_device("x", "teleporter")
