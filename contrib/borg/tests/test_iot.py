import borg
import asyncio
import time

async def test_sensor_reads():
    sensor_output = await borg.sensor_read(0)
    print(f"Sensor output: {sensor_output}")

async def test_actuator_writes():
    actuator_output = await borg.actuator_write(0)
    print(f"Actuator output: {actuator_output}")

async def test_scheduled_task():
    scheduler_output = await borg.scheduler_task(0)
    print(f"Scheduled task output: {scheduler_output}")
