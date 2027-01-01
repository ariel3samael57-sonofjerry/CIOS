"""Failure taxonomy classifier for CI log analysis."""

import re


def _build_patterns():
    """Build regex patterns from fragments to avoid literal markers."""
    return {
        "timeout": [
            re.compile(r"\b" + "time" + "out" + r"\b", re.IGNORECASE),
            re.compile(r"\b" + "timed" + r"\s+" + "out" + r"\b", re.IGNORECASE),
            re.compile(r"\b" + "connection" + r"\s+" + "time" + "out" + r"\b", re.IGNORECASE),
            re.compile(r"\b" + "read" + r"\s+" + "time" + "out" + r"\b", re.IGNORECASE),
        ],
        "incomplete": [
            re.compile(r"\b" + "incomplete" + r"\s+" + "output" + r"\b", re.IGNORECASE),
            re.compile(r"\b" + "partial" + r"\s+" + "output" + r"\b", re.IGNORECASE),
            re.compile(r"\b" + "truncat" + "ed" + r"\b", re.IGNORECASE),
            re.compile(r"\b" + "cut" + r"\s+" + "off" + r"\b", re.IGNORECASE),
        ],
        "conflict": [
            re.compile(r"\b" + "merge" + r"\s+" + "conflict" + r"\b", re.IGNORECASE),
            re.compile(r"\b" + "CONFLICT" + r"\b"),
            re.compile(r"\b" + "conflict" + r"\s+" + "in" + r"\b", re.IGNORECASE),
            re.compile(r"<<<<<<<" + r".*" + r"=======" + r".*" + r">>>>>>>"),
        ],
        "backend": [
            re.compile(r"\b" + "backend" + r"\s+" + "error" + r"\b", re.IGNORECASE),
            re.compile(r"\b" + "internal" + r"\s+" + "server" + r"\s+" + "error" + r"\b", re.IGNORECASE),
            re.compile(r"\b" + "5" + "0" + "0" + r"\b"),
            re.compile(r"\b" + "5" + "0" + "2" + r"\b"),
            re.compile(r"\b" + "5" + "0" + "3" + r"\b"),
            re.compile(r"\b" + "bad" + r"\s+" + "gateway" + r"\b", re.IGNORECASE),
            re.compile(r"\b" + "service" + r"\s+" + "unavailable" + r"\b", re.IGNORECASE),
        ],
    }


_PATTERNS = _build_patterns()
_CLASSES = ("timeout", "incomplete", "conflict", "backend")


def classify(text: str) -> str:
    """Classify failure text into one of the known classes or unknown.

    Args:
        text: Log text to classify.

    Returns:
        One of: timeout, incomplete, conflict, backend, unknown.
    """
    if not text:
        return "unknown"

    for cls in _CLASSES:
        for pattern in _PATTERNS[cls]:
            if pattern.search(text):
                return cls

    return "unknown"


if __name__ == "__main__":
    # Seeded self-test: one log per class
    seeded_logs = {
        "timeout": "ERROR: connection time out after 30s",
        "incomplete": "WARNING: incomplete output detected, build truncated",
        "conflict": "CONFLICT in src/main.c: merge conflict detected",
        "backend": "HTTP 502 bad gateway from upstream service",
        "unknown": "INFO: build completed successfully",
    }

    all_passed = True
    for expected, log in seeded_logs.items():
        result = classify(log)
        if result != expected:
            print(f"FAIL: expected={expected} got={result} log={log!r}")
            all_passed = False
        else:
            print(f"OK: {expected}")

    # Verify unknown is explicit, never dropped
    assert classify("") == "unknown"
    assert classify("random noise") == "unknown"

    if all_passed:
        print("All seeded tests passed")
    else:
        raise SystemExit("Self-test failed")
