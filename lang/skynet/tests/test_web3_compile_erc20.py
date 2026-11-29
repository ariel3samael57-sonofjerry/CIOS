import os
import subprocess
import tempfile
import pytest

def test_compile_erc20_template():
    # Check if solc is available
    try:
        subprocess.run(["solc", "--version"], capture_output=True, check=True)
    except (subprocess.CalledProcessError, FileNotFoundError):
        pytest.skip("solc not available")

    # Minimal ERC-20 template
    erc20_source = """
    pragma solidity ^0.8.0;

    contract ERC20 {
        string public name;
        string public symbol;
        uint8 public decimals = 18;
        uint256 public totalSupply;
        mapping(address => uint256) public balanceOf;
        mapping(address => mapping(address => uint256)) public allowance;

        event Transfer(address indexed from, address indexed to, uint256 value);
        event Approval(address indexed owner, address indexed spender, uint256 value);

        constructor(string memory _name, string memory _symbol, uint256 _initialSupply) {
            name = _name;
            symbol = _symbol;
            totalSupply = _initialSupply;
            balanceOf[msg.sender] = _initialSupply;
            emit Transfer(address(0), msg.sender, _initialSupply);
        }

        function transfer(address to, uint256 value) public returns (bool) {
            require(balanceOf[msg.sender] >= value, "Insufficient balance");
            balanceOf[msg.sender] -= value;
            balanceOf[to] += value;
            emit Transfer(msg.sender, to, value);
            return true;
        }
    }
    """

    with tempfile.NamedTemporaryFile(mode='w', suffix='.sol', delete=False) as f:
        f.write(erc20_source)
        sol_path = f.name

    try:
        result = subprocess.run(["solc", "--bin", sol_path], capture_output=True, text=True)
        assert result.returncode == 0, f"solc failed: {result.stderr}"
        # `solc --bin` prints the bytecode as raw hex under a "Binary:"
        # header (no "0x" prefix), so check for that section instead.
        assert "Binary:" in result.stdout, "No bytecode section in output"
        binary = result.stdout.split("Binary:", 1)[1].strip()
        assert binary and all(c in "0123456789abcdef" for c in binary), "No bytecode found in output"
    finally:
        os.unlink(sol_path)
