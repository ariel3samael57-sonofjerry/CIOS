// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

contract Vesting {
    address public beneficiary;
    uint256 public start;
    uint256 public duration;
    uint256 public total;
    uint256 public released;

    event Release(uint256 amount);

    constructor(address _beneficiary, uint256 _start, uint256 _duration, uint256 _total) {
        require(_beneficiary != address(0), "beneficiary zero");
        require(_duration > 0, "duration zero");
        require(_total > 0, "total zero");
        beneficiary = _beneficiary;
        start = _start;
        duration = _duration;
        total = _total;
    }

    function vestedAmount() public view returns (uint256) {
        if (block.timestamp >= start + duration) {
            return total;
        }
        if (block.timestamp <= start) {
            return 0;
        }
        return (total * (block.timestamp - start)) / duration;
    }

    function release() external {
        require(msg.sender == beneficiary, "not beneficiary");
        uint256 vested = vestedAmount();
        uint256 amount = vested - released;
        require(amount > 0, "nothing to release");
        released += amount;
        emit Release(amount);
        // In a real token contract, transfer tokens here.
        // For this template, we just track the state.
    }
}
