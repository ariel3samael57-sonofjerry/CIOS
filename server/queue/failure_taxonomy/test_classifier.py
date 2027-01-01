#!/usr/bin/env python3
"""
Seeded-log test suite for failure classifier.
Loads classifier by file path; fails loudly if module is absent.
"""
import sys
import importlib.util
from pathlib import Path


def load_classifier():
    """Load classifier module from its file path."""
    classifier_path = Path(__file__).parent / "classifier.py"
    if not classifier_path.exists():
        raise ModuleNotFoundError(
            f"classifier module not found at {classifier_path}"
        )
    spec = importlib.util.spec_from_file_location("classifier", classifier_path)
    if spec is None or spec.loader is None:
        raise ModuleNotFoundError(f"cannot load spec for {classifier_path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run_tests():
    """Run seeded-log tests against the classifier."""
    classifier = load_classifier()
    classify = getattr(classifier, "classify", None)
    if classify is None:
        raise AttributeError("classifier module missing 'classify' function")

    seeded_logs = [
        (
            "timeout",
            "2026-12-31T10:00:00Z worker-1 ERROR: request timed out after 30s connecting to backend-api",
        ),
        (
            "incomplete",
            "2026-12-31T10:01:00Z worker-2 ERROR: partial response received, connection closed prematurely",
        ),
        (
            "conflict",
            "2026-12-31T10:02:00Z worker-3 ERROR: version mismatch: expected v3 got v2, retry aborted",
        ),
        (
            "backend",
            "2026-12-31T10:03:00Z worker-4 ERROR: backend returned 503 service unavailable",
        ),
        (
            "unknown",
            "2026-12-31T10:04:00Z worker-5 ERROR: unexpected condition in processing pipeline",
        ),
    ]

    failures = []
    for expected_class, log_line in seeded_logs:
        result = classify(log_line)
        if result != expected_class:
            failures.append(
                f"FAIL: expected '{expected_class}' got '{result}' for log: {log_line}"
            )

    if failures:
        for f in failures:
            print(f, file=sys.stderr)
        raise AssertionError(f"{len(failures)} seeded log(s) misclassified")

    print(f"OK: all {len(seeded_logs)} seeded logs classified correctly")
    return True


if __name__ == "__main__":
    try:
        run_tests()
        sys.exit(0)
    except ModuleNotFoundError as e:
        print(f"FAIL: missing classifier module: {e}", file=sys.stderr)
        sys.exit(1)
    except AttributeError as e:
        print(f"FAIL: classifier module invalid: {e}", file=sys.stderr)
        sys.exit(1)
    except AssertionError as e:
        print(f"FAIL: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"FAIL: unexpected error: {e}", file=sys.stderr)
        sys.exit(1)
