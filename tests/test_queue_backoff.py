def classify(reason):
    if reason == "workflow-invalid":
        return ("infra-ci", False, True)
    if reason == "test-fail":
        return ("test", True, False)
    if reason == "provider-limit":
        return ("infra", True, False)
    return ("other", False, False)

def backoff(n):
    return min(n, 2)

def test_workflow_invalid_no_streak():
    assert classify("workflow-invalid") == ("infra-ci", False, True)

def test_genuine_test_increments():
    assert classify("test-fail") == ("test", True, False)

def test_backoff_cap_streak8():
    assert backoff(8) <= 2

def test_provider_limit_unchanged():
    assert classify("provider-limit") == ("infra", True, False)
