// Copyright 2023 Your Name <your.email@example.com>

/// Stub implementation of sensor HAL for Reptilian
///
/// This module provides a minimal set of functions to simulate sensor data retrieval.
/// It uses a simple in-memory structure to store sensor readings.
///
/// Usage:
/// ```
/// let sensor_data = get_sensor_data();
/// assert_eq!(sensor_data.temperature, 25.0);
/// assert_eq!(sensor_data.humidity, 50.0);
/// println!("PASS");
/// ```

#[derive(Debug)]
pub struct SensorData {
    pub temperature: f32,
    pub humidity: f32,
}

fn get_sensor_data() -> SensorData {
    // Simulated sensor data
    SensorData {
        temperature: 25.0,
        humidity: 50.0,
    }
}

fn main() {
    let sensor_data = get_sensor_data();
    assert_eq!(sensor_data.temperature, 25.0);
    assert_eq!(sensor_data.humidity, 50.0);
    println!("PASS");
}
