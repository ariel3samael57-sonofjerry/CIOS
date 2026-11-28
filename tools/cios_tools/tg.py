"""
Utilities for Telegram notifications and scheduling guard.

Functions:
  notify_with_retry(url, payload, retries=3, backoff=1)
  protected_schedule_guard(action)
  live_status_builder(status)
  draft_builder(text)
"""

import json
import time
import hashlib
import os
from urllib import request, error

PROTECTED_SCHEDULE_FILE = "state/protected-schedule.json"

def notify_with_retry(url, payload, retries=3, backoff=1):
    """
    Send a POST request to the given URL with the provided payload.
    Retries on network errors up to `retries` times, waiting `backoff`
    seconds between attempts.
    """
    data = json.dumps(payload).encode("utf-8")
    req = request.Request(url, data=data, headers={"Content-Type": "application/json"})
    attempt = 0
    while attempt <= retries:
        try:
            with request.urlopen(req, timeout=10) as resp:
                return resp.read().decode("utf-8")
        except (error.URLError, error.HTTPError):
            if attempt == retries:
                raise
            time.sleep(backoff)
            attempt += 1

def protected_schedule_guard(action):
    """
    Check if the given action is allowed according to the protected-schedule.json.
    The JSON file maps actions to a boolean flag. If the file is missing or the
    action is not present, the action is denied.
    """
    try:
        with open(PROTECTED_SCHEDULE_FILE, "r") as f:
            schedule = json.load(f)
    except FileNotFoundError:
        return False
    return schedule.get(action, False)

def live_status_builder(status):
    """
    Build a compact status string from a dictionary.
    Keys and values are joined by ':' and entries by ';'.
    Example: {'uptime': '5h', 'load': '0.5'} -> 'uptime:5h;load:0.5'
    """
    parts = []
    for k, v in status.items():
        parts.append(f"{k}:{v}")
    return ";".join(parts)

def draft_builder(text):
    """
    Produce a deterministic draft string of <=280 characters.
    The draft is the SHA256 hex digest of the input text, truncated to 280 chars.
    """
    digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
    return digest[:280]

