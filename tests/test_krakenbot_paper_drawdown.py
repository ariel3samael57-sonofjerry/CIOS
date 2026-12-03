import pytest

# Import the drawdown and MAE helper functions from the krakenbot package.
# The actual module path may vary; adjust if necessary.
try:
    from krakenbot.paper_drawdown import compute_drawdown, compute_mae
except ImportError as e:
    pytest.fail(f"Failed to import drawdown helpers: {e}")


def test_compute_drawdown_returns_valid_range():
    """
    Verify that compute_drawdown returns a float within the expected bounds
    for a simple price series.
    """
    prices = [100.0, 80.0, 120.0, 60.0, 130.0]
    result = compute_drawdown(prices)
    assert isinstance(result, float), "Result should be a float"
    # Drawdown is a non‑negative fraction of the peak price, never exceeding 1.0
    assert 0.0 <= result <= 1.0, f"Drawdown out of bounds: {result}"


def test_compute_mae_returns_valid_range():
    """
    Verify that compute_mae returns a non‑negative float for a simple price series.
    """
    prices = [100.0, 80.0, 120.0, 60.0, 130.0]
    result = compute_mae(prices)
    assert isinstance(result, float), "Result should be a float"
    assert result >= 0.0, f"MAE should be non‑negative: {result}"
