"""Signal filter for Kraken SD entries."""


class SignalFilter:
    def __init__(self, rvol_gate_enabled: bool = False, rvol_min_precision: float = 0.30):
        self.rvol_gate_enabled = rvol_gate_enabled
        self.rvol_min_precision = rvol_min_precision

    def should_enter(self, signal: dict) -> bool:
        """
        Determine if a signal should be entered.

        Args:
            signal: Dictionary containing signal components and metadata.

        Returns:
            True if the signal passes the filter, False otherwise.
        """
        if not self.rvol_gate_enabled:
            return True

        components = signal.get("components", [])
        if not components:
            return True

        # Check if 'flag:rvol' is the only support component
        rvol_only = all(c == "flag:rvol" for c in components)
        if not rvol_only:
            return True

        # If only rvol, check realized precision
        precision = signal.get("realized_precision", 0.0)
        return precision >= self.rvol_min_precision


if __name__ == "__main__":
    # Basic self-test
    sf = SignalFilter(rvol_gate_enabled=True, rvol_min_precision=0.30)

    # Should reject: only rvol, low precision
    assert sf.should_enter({"components": ["flag:rvol"], "realized_precision": 0.25}) is False

    # Should accept: only rvol, high precision
    assert sf.should_enter({"components": ["flag:rvol"], "realized_precision": 0.35}) is True

    # Should accept: multiple components
    assert sf.should_enter({"components": ["flag:rvol", "trend:up"], "realized_precision": 0.10}) is True

    # Should accept: gate disabled
    sf_disabled = SignalFilter(rvol_gate_enabled=False)
    assert sf_disabled.should_enter({"components": ["flag:rvol"], "realized_precision": 0.0}) is True
