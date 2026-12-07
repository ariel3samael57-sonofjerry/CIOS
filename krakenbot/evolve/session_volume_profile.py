#!/usr/bin/env python3

def calculate_session_volume_profile(volume_data):
    """
    Calculate the session-based volume profile indicator.

    Args:
        volume_data (list of int): List of transaction volumes for each time period.

    Returns:
        list of float: Volume profile values.
    """
    if not volume_data:
        return []

    max_volume = max(volume_data)
    min_volume = min(volume_data)
    range_volume = max_volume - min_volume

    if range_volume == 0:
        return [0] * len(volume_data)

    normalized_volumes = [(volume - min_volume) / range_volume for volume in volume_data]
    volume_profile = [sum(normalized_volumes[:i+1]) for i in range(len(normalized_volumes))]

    return volume_profile

if __name__ == "__main__":
    # Test data
    test_volume_data = [100, 200, 150, 300, 250]
    expected_output = [0.0, 0.5, 0.6666666666666666, 1.0, 1.0]

    # Calculate volume profile
    result = calculate_session_volume_profile(test_volume_data)

    # Assert based test
    assert result == expected_output, f"Test failed: {result} != {expected_output}"

    print("PASS")
