#!/usr/bin/env python3

# Basic Circuit Timing Analyzer

def calculate_timing(delay, frequency):
    """Calculate the timing based on delay and frequency."""
    return delay / frequency

class Circuit:
    def __init__(self, name, delay, frequency):
        self.name = name
        self.delay = delay
        self.frequency = frequency

    def get_timing(self):
        """Get the calculated timing."""
        return calculate_timing(self.delay, self.frequency)

if __name__ == "__main__":
    # Test data
    test_circuit = Circuit("TestCircuit", 10, 1000)
    
    # Calculate and print timing
    timing = test_circuit.get_timing()
    print(f"Timing for {test_circuit.name}: {timing} ns")

    # Assert-based test
    assert abs(timing - 0.01) < 0.001, "Test failed"
    print("PASS")
