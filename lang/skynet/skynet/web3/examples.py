"""
Offline-friendly examples for the Skynet web3 standard library.
No mainnet, no real keys.
"""


def get_example_contract():
    """
    Returns a minimal Solidity contract source string for testing.
    """
    return (
        "pragma solidity ^0.8.0;\n"
        "contract Example {\n"
        "    uint256 public value;\n"
        "    function setValue(uint256 _value) public {\n"
        "        value = _value;\n"
        "    }\n"
        "}\n"
    )
