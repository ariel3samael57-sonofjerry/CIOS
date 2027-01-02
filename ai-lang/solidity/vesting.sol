// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

contract VestingSchedule {
    uint256 public constant VESTING_PERIOD = 365 days;
    uint256 public constant CLIFF_PERIOD = 30 days;

    uint256 public startTimestamp;
    uint256 public totalAmount;
    uint256 public releasedAmount;

    event VestingStarted(uint256 startTimestamp, uint256 totalAmount);
    event AmountReleased(uint256 amount, uint256 totalReleased);

    constructor(uint256 _totalAmount) {
        require(_totalAmount > 0, "Total amount must be positive");
        totalAmount = _totalAmount;
        startTimestamp = block.timestamp;
        emit VestingStarted(startTimestamp, totalAmount);
    }

    function calculateVestedAmount() public view returns (uint256) {
        uint256 elapsed = block.timestamp - startTimestamp;
        
        if (elapsed < CLIFF_PERIOD) {
            return 0;
        }

        if (elapsed >= VESTING_PERIOD) {
            return totalAmount;
        }

        uint256 vested = (totalAmount * (elapsed - CLIFF_PERIOD)) / (VESTING_PERIOD - CLIFF_PERIOD);
        return vested;
    }

    function release() public {
        uint256 vestedAmount = calculateVestedAmount();
        uint256 releasable = vestedAmount - releasedAmount;
        
        require(releasable > 0, "No amount to release");

        releasedAmount = vestedAmount;
        emit AmountReleased(releasable, releasedAmount);
    }
}
