// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

/**
 * @title ParityERC20
 * @notice ERC-20 token for the X2 cross-language parity corpus, as
 *         emitted by the AI lang emitter (contrib/ai-lang/sol-emit-aigen)
 *         from parity/erc20/erc20.dsl.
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

    /**
     * @dev Initializes the token with name, symbol, and initial supply.
     * @param _name Token name
     * @param _symbol Token symbol
     * @param _initialSupply Initial supply to mint to deployer
     */
    constructor(
        string memory _name,
        string memory _symbol,
        uint256 _initialSupply
    ) {
        name = _name;
        symbol = _symbol;
        totalSupply = _initialSupply;
        balanceOf[msg.sender] = _initialSupply;
        emit Transfer(address(0), msg.sender, _initialSupply);
    }

    /**
     * @dev Transfers tokens from the caller to a recipient.
     * @param to Recipient address
     * @param value Amount to transfer
     * @return True on success
     */
    function transfer(address to, uint256 value) external returns (bool) {
        _transfer(msg.sender, to, value);
        return true;
    }

    /**
     * @dev Approves a spender to use tokens on behalf of the caller.
     * @param spender Address authorized to spend
     * @param value Maximum amount approved
     * @return True on success
     */
    function approve(address spender, uint256 value) external returns (bool) {
        _approve(msg.sender, spender, value);
        return true;
    }

    /**
     * @dev Transfers tokens from one account to another using allowance.
     * @param from Source address
     * @param to Destination address
     * @param value Amount to transfer
     * @return True on success
     */
    function transferFrom(address from, address to, uint256 value) external returns (bool) {
        _spendAllowance(from, msg.sender, value);
        _transfer(from, to, value);
        return true;
    }

    /**
     * @dev Internal transfer logic with balance checks.
     * @param from Source address
     * @param to Destination address
     * @param value Amount to transfer
     */
    function _transfer(address from, address to, uint256 value) internal {
        if (to == address(0)) {
            revert ZeroAddress();
        }
        uint256 currentBalance = balanceOf[from];
        if (currentBalance < value) {
            revert InsufficientBalance(from, currentBalance, value);
        }
        unchecked {
            balanceOf[from] = currentBalance - value;
        }
        balanceOf[to] += value;
        emit Transfer(from, to, value);
    }

    /**
     * @dev Internal approval logic.
     * @param owner Token owner
     * @param spender Address authorized to spend
     * @param value Maximum amount approved
     */
    function _approve(address owner, address spender, uint256 value) internal {
        if (owner == address(0) || spender == address(0)) {
            revert ZeroAddress();
        }
        allowance[owner][spender] = value;
        emit Approval(owner, spender, value);
    }

    /**
     * @dev Decreases allowance and reverts if insufficient.
     * @param owner Token owner
     * @param spender Address authorized to spend
     * @param value Amount to spend
     */
    function _spendAllowance(address owner, address spender, uint256 value) internal {
        uint256 currentAllowance = allowance[owner][spender];
        if (currentAllowance < value) {
            revert InsufficientAllowance(spender, currentAllowance, value);
        }
        unchecked {
            allowance[owner][spender] = currentAllowance - value;
        }
    }
}
