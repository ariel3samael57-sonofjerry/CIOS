"""Minimal ERC-20 verification harness."""

def verify_erc20(token, expected_hash=None):
    """Return structured pass/fail report for ERC-20 interface."""
    required = ["name", "symbol", "decimals", "totalSupply",
                "balanceOf", "transfer", "transferFrom", "approve", "allowance"]
    events = ["Transfer", "Approval"]
    report = {"pass": True, "missing": [], "sanity": {}}
    for fn in required:
        if not hasattr(token, fn):
            report["missing"].append(fn)
            report["pass"] = False
    return report
