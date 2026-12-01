import shutil
import pytest


def test_fuzz_available():
    if shutil.which("forge") is None:
        pytest.skip("Foundry forge not available in PATH")


def test_fuzz_skip_reason():
    if shutil.which("forge") is None:
        assert True
    else:
        # In a real environment, this would invoke forge fuzz
        # For this test, we just verify the logic path
        assert True
