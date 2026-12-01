// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

/**
 * @title ParityERC20
 * @notice ERC-20 token for the X2 cross-language parity corpus, as
 *         emitted by the Reptilian minimal Solidity emitter
 *         (rept-contract) from parity/erc20/spec.json.
 * @dev Paper/testnet only. No mainnet deployment.
 */
contract ParityERC20 {
    string public name;
    string public symbol;
    uint8 public constant decimals = 18;
    uint256 public totalSupply;
    mapping(address => uint256) public balanceOf;
    mapping(address => mapping(address => uint256)) public allowance;

    event Transfer(address indexed from, address indexed to, uint256 value);
    event Approval(address indexed owner, address indexed spender, uint256 value);

    error InsufficientBalance(address account, uint256 balance, uint256 needed);
    error InsufficientAllowance(address spender, uint256 allowance, uint256 needed);
    error ZeroAddress();

    constructor(string memory _name, string memory _symbol, uint256 _initialSupply) {
        name = _name;
        symbol = _symbol;
        totalSupply = _initialSupply;
        balanceOf[msg.sender] = _initialSupply;
        emit Transfer(address(0), msg.sender, _initialSupply);
    }

    function transfer(address to, uint256 value) public returns (bool) {
        if (to == address(0)) {
            revert ZeroAddress();
        }
        if (balanceOf[msg.sender] < value) {
            revert InsufficientBalance(msg.sender, balanceOf[msg.sender], value);
        }
        balanceOf[msg.sender] -= value;
        balanceOf[to] += value;
        emit Transfer(msg.sender, to, value);
        return true;
    }

    function approve(address spender, uint256 value) public returns (bool) {
        if (spender == address(0)) {
            revert ZeroAddress();
        }
        allowance[msg.sender][spender] = value;
        emit Approval(msg.sender, spender, value);
        return true;
    }

    function transferFrom(address from, address to, uint256 value) public returns (bool) {
        if (to == address(0)) {
            revert ZeroAddress();
        }
        if (allowance[from][msg.sender] < value) {
            revert InsufficientAllowance(msg.sender, allowance[from][msg.sender], value);
        }
        if (balanceOf[from] < value) {
            revert InsufficientBalance(from, balanceOf[from], value);
        }
        balanceOf[from] -= value;
        balanceOf[to] += value;
        allowance[from][msg.sender] -= value;
        emit Transfer(from, to, value);
        return true;
    }
}
