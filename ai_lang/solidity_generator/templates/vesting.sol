// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

/// @title Token Vesting Contract
/// @notice Simple linear vesting for ERC20 tokens.
contract TokenVesting {
    address public immutable token;
    address public immutable beneficiary;
    uint256 public immutable start;
    uint256 public immutable cliff;
    uint256 public immutable duration;
    uint256 public released;

    event TokensReleased(uint256 amount);

    /// @param _token Address of the ERC20 token contract.
    /// @param _beneficiary Address receiving the vested tokens.
    /// @param _start Timestamp when vesting starts.
    /// @param _cliff Duration in seconds before any tokens vest.
    /// @param _duration Total vesting duration in seconds.
    constructor(
        address _token,
        address _beneficiary,
        uint256 _start,
        uint256 _cliff,
        uint256 _duration
    ) {
        require(_beneficiary != address(0), "Beneficiary zero");
        require(_token != address(0), "Token zero");
        require(_duration > 0, "Duration zero");
        require(_cliff <= _duration, "Cliff > duration");

        token = _token;
        beneficiary = _beneficiary;
        start = _start;
        cliff = _start + _cliff;
        duration = _duration;
    }

    /// @notice Release vested tokens to beneficiary.
    function release() external {
        uint256 vested = _vestedAmount();
        uint256 unreleased = vested - released;
        require(unreleased > 0, "No tokens to release");
        released = vested;
        emit TokensReleased(unreleased);
        IERC20(token).transfer(beneficiary, unreleased);
    }

    function _vestedAmount() internal view returns (uint256) {
        uint256 totalBalance = IERC20(token).balanceOf(address(this)) + released;
        if (block.timestamp < cliff) {
            return 0;
        } else if (block.timestamp >= start + duration) {
            return totalBalance;
        } else {
            uint256 elapsed = block.timestamp - start;
            return (totalBalance * elapsed) / duration;
        }
    }
}

interface IERC20 {
    function balanceOf(address account) external view returns (uint256);
    function transfer(address recipient, uint256 amount) external returns (bool);
}
