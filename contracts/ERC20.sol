// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

/**
 * @title Minimal ERC20 Token
 * @dev This is a minimal implementation of the ERC20 standard for local EVM unit tests.
 * It includes basic functionality: name, symbol, decimals, totalSupply, balances,
 * transfer, approve, transferFrom, and allowance. No external dependencies are used.
 */
contract ERC20 {
    string public name;
    string public symbol;
    uint8 public decimals;
    uint256 public totalSupply;

    mapping(address => uint256) private _balances;
    mapping(address => mapping(address => uint256)) private _allowances;

    event Transfer(address indexed from, address indexed to, uint256 value);
    event Approval(address indexed owner, address indexed spender, uint256 value);

    /**
     * @dev Constructor that gives msg.sender all of existing tokens.
     * @param _name Token name.
     * @param _symbol Token symbol.
     * @param _decimals Token decimals.
     * @param _initialSupply Initial token supply.
     */
    constructor(
        string memory _name,
        string memory _symbol,
        uint8 _decimals,
        uint256 _initialSupply
    ) {
        name = _name;
        symbol = _symbol;
        decimals = _decimals;
        totalSupply = _initialSupply;
        _balances[msg.sender] = _initialSupply;
        emit Transfer(address(0), msg.sender, _initialSupply);
    }

    /**
     * @dev Returns the balance of the specified address.
     * @param account The address to query.
     * @return The balance of the address.
     */
    function balanceOf(address account) external view returns (uint256) {
        return _balances[account];
    }

    /**
     * @dev Transfer token to a specified address.
     * @param to The address to transfer to.
     * @param amount The amount to be transferred.
     * @return success True if the operation succeeded.
     */
    function transfer(address to, uint256 amount) external returns (bool) {
        _transfer(msg.sender, to, amount);
        return true;
    }

    /**
     * @dev Approve the passed address to spend the specified amount of tokens on behalf of msg.sender.
     * @param spender The address authorized to spend.
     * @param
