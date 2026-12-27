import pathlib
import importlib.util
import pytest

def _load_self_dev_module():
    """
    Load the `forexbot-self-dev.py` module without relying on a package import.
    """
    module_path = pathlib.Path(__file__).resolve().parents[1] / "forexbot-self-dev.py"
    spec = importlib.util.spec_from_file_location("forexbot_self_dev", module_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)  # type: ignore[assignment]
    return module

def test_units_per_trade_hard_cap_rejection():
    mod = _load_self_dev_module()
    with pytest.raises(ValueError):
        mod.enforce_units_cap(600_000)

def test_units_per_trade_hard_cap_acceptance():
    mod = _load_self_dev_module()
    # Should not raise for values at or below the cap
    mod.enforce_units_cap(500_000)
    mod.enforce_units_cap(1)
