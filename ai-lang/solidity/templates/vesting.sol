// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

/**
 * @title SimpleVesting
 * @dev Linear vesting with cliff, revocable by admin.
 * Template for AI lang Solidity generator.
 */
contract SimpleVesting {
    address public immutable beneficiary;
    address public immutable token;
    address public admin;

    uint256 public immutable start;
    uint256 public immutable cliff;
    uint256 public immutable duration;
    uint256 public immutable totalAmount;

    uint256 public released;
    bool public revoked;

    event Released(address indexed beneficiary, uint256 amount);
    event Revoked(address indexed admin);

    constructor(
        address _beneficiary,
        address _token,
        uint256 _start,
        uint256 _cliff,
        uint256 _duration,
        uint256 _totalAmount
    ) {
        require(_beneficiary != address(0), "zero beneficiary");
        require(_token != address(0), "zero token");
        require(_duration > 0, "zero duration");
        require(_cliff <= _duration, "cliff > duration");
        require(_totalAmount > 0, "zero amount");

        beneficiary = _beneficiary;
        token = _token;
        admin = msg.sender;
        start = _start;
        cliff = _cliff;
        duration = _duration;
        totalAmount = _totalAmount;
    }

    function vestedAmount() public view returns (uint256) {
        if (revoked) return 0;
        uint256 now = block.timestamp;
        if (now < start + cliff) return 0;
        if (now >= start + duration) return totalAmount;
        return (totalAmount * (now - start)) / duration;
    }

    function releasable() public view returns (uint256) {
        return vestedAmount() - released;
    }

    function release() external {
        require(msg.sender == beneficiary, "only beneficiary");
        uint256 amount = releasable();
        require(amount > 0, "nothing to release");
        released += amount;
        IERC20(token).safeTransfer(beneficiary, amount);
        emit Released(beneficiary, amount);
    }

    function revoke() external {
        require(msg.sender == admin, "only admin");
        require(!revoked, "already revoked");
        revoked = true;
        uint256 remaining = totalAmount - released;
        if (remaining > 0) {
            IERC20(token).safeTransfer(admin, remaining);
        }
        emit Revoked(admin);
    }

    function setAdmin(address _admin) external {
        require(msg.sender == admin, "only admin");
        require(_admin != address(0), "zero admin");
        admin = _admin;
    }
}

interface IERC20 {
    function safeTransfer(address to, uint256 value) external returns (bool);
    function balanceOf(address account) external view returns (uint256);
    function transfer(address to, uint256 value) external returns (bool);
}
