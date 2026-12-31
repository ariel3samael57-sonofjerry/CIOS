import sys
import json
from collections import defaultdict

def classify(record):
    """
    Deterministic classification rules for failed jobs.
    Returns a string class name.
    """
    if not isinstance(record, dict):
        return "unknown"
    
    error = str(record.get("error", "")).lower()
    job_type = str(record.get("type", "")).lower()
    status = str(record.get("status", "")).lower()
    
    # Rule 1: Timeout
    if "timeout" in error or "timed out" in error:
        return "timeout"
        
    # Rule 2: Compilation/Build errors
    if "compile" in error or "build" in error or "syntax" in error:
        return "build_error"
        
    # Rule 3: Test failures
    if "test" in error or "assertion" in error or "failed test" in error:
        return "test_failure"
        
    # Rule 4: Resource limits
    if "memory" in error or "oom" in error or "killed" in error:
        return "resource_limit"
        
    # Rule 5: Network/IO
    if "network" in error or "connection" in error or "io error" in error:
        return "network_io"
        
    # Rule 6: Permission/Access
    if "permission" in error or "access denied" in error or "forbidden" in error:
        return "permission"
        
    # Rule 7: Logic/Validation
    if "invalid" in error or "validation" in error or "bad request" in error:
        return "validation"
        
    # Rule 8: Unknown
    return "unknown"

def main():
    # Read input
    if len(sys.argv) > 1:
        with open(sys.argv[1], 'r') as f:
            lines = f.readlines()
    else:
        lines = sys.stdin.readlines()

    records = []
    for line in lines:
        line = line.strip()
        if not line:
            continue
        try:
            rec = json.loads(line)
            records.append(rec)
        except json.JSONDecodeError:
            continue

    total = len(records)
    if total == 0:
        print("Total failed jobs: 0")
        print("Coverage: 100.00%")
        return

    counts = defaultdict(int)
    examples = defaultdict(list)
    
    for rec in records:
        cls = classify(rec)
        counts[cls] += 1
        job_id = rec.get("id", "unknown_id")
        if len(examples[cls]) < 3:
            examples[cls].append(job_id)

    # Calculate coverage (non-unknown)
    unknown_count = counts.get("unknown", 0)
    classified_count = total - unknown_count
    coverage = (classified_count / total) * 100 if total > 0 else 0.0

    # Sort by count descending, then by name ascending
    sorted_classes = sorted(counts.items(), key=lambda x: (-x[1], x[0]))

    print(f"Total failed jobs: {total}")
    print(f"Coverage: {coverage:.2f}%")
    print("-" * 40)
    
    for cls, count in sorted_classes:
        ex_ids = ", ".join(examples[cls]) if examples[cls] else "none"
        print(f"{cls}: {count} (examples: {ex_ids})")

if __name__ == "__main__":
    # Self-test
    test_data = [
        {"id": "job1", "error": "Connection timeout", "type": "build"},
        {"id": "job2", "error": "Syntax error in main.c", "type": "build"},
        {"id": "job3", "error": "Assertion failed in test_x", "type": "test"},
        {"id": "job4", "error": "Out of memory", "type": "run"},
        {"id": "job5", "error": "Unknown error code 999", "type": "misc"},
        {"id": "job6", "error": "Permission denied", "type": "deploy"},
        {"id": "job7", "error": "Invalid input format", "type": "api"},
        {"id": "job8", "error": "Network unreachable", "type": "net"},
        {"id": "job9", "error": "Build failed: linker error", "type": "build"},
        {"id": "job10", "error": "Test suite crashed", "type": "test"}
    ]
    
    # Simulate stdin
    import io
    old_stdin = sys.stdin
    sys.stdin = io.StringIO("\n".join(json.dumps(r) for r in test_data))
    
    # Capture stdout
    old_stdout = sys.stdout
    sys.stdout = io.StringIO()
    
    main()
    
    output = sys.stdout.getvalue()
    sys.stdout = old_stdout
    sys.stdin = old_stdin

    # Verify
    assert "Total failed jobs: 10" in output, f"Expected total 10, got: {output}"
    assert "Coverage: 90.00%" in output, f"Expected 90% coverage, got: {output}"
    assert "timeout: 1" in output
    assert "build_error: 2" in output
    assert "test_failure: 2" in output
    assert "resource_limit: 1" in output
    assert "unknown: 1" in output
    assert "permission: 1" in output
    assert "validation: 1" in output
    assert "network_io: 1" in output
    
    print("Self-test passed.")
