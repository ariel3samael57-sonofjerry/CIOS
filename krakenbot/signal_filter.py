"""
Utility functions for filtering signals based on time of day.
"""

import datetime

def filter_by_hour(dt: datetime.datetime) -> bool:
    """
    Return False if the given datetime falls within the high‑false‑positive window
    of 12:00 to 19:59 Eastern Time. Otherwise return True.
    """
    # Convert to Eastern Time (UTC-5 or UTC-4 depending on DST). For simplicity,
    # assume UTC-5 (standard time). Adjust as needed for DST handling.
    eastern_offset = datetime.timedelta(hours=-5)
    eastern_dt = dt + eastern_offset
    hour = eastern_dt.hour
    return not (12 <= hour < 20)

