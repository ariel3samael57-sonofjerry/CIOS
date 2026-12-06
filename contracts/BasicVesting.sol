// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

contract BasicVesting {
    address public beneficiary;
    uint256 public start;
    uint256 public duration;
    uint256 public total;

    constructor(address _beneficiary, uint256 _duration, uint256 _total) {
        beneficiary = _beneficiary;
        start = block.timestamp;
        duration = _duration;
        total = _total;
    }

    function vested() public view returns (uint256) {
        if (block.timestamp >= start + duration) return total;
        return total * (block.timestamp - start) / duration;
    }
}
