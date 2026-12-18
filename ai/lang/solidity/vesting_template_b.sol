// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

/// @title VestingTemplateB - Extended vesting with cliff and revocation
/// @notice Part B: Adds cliff, revocation, and multi-beneficiary support
contract VestingTemplateB {
    struct Schedule {
        uint256 start;
        uint256 cliff;
        uint256 duration;
        uint256 totalAmount;
        bool revoked;
        address beneficiary;
    }

    mapping(bytes32 => Schedule) public schedules;
    mapping(bytes32 => uint256) public released;
    IERC20 public immutable token;

    event ScheduleCreated(bytes32 indexed id, address indexed beneficiary, uint256 amount);
    event Released(bytes32 indexed id, uint256 amount);
    event Revoked(bytes32 indexed id);
    event BeneficiaryChanged(bytes32 indexed id, address indexed oldBeneficiary, address indexed newBeneficiary);

    constructor(IERC20 _token) {
        token = _token;
    }

    /// @notice Create a new vesting schedule with cliff
    function createSchedule(
        bytes32 id,
        address beneficiary,
        uint256 start,
        uint256 cliff,
        uint256 duration,
        uint256 amount
    ) external {
        require(schedules[id].totalAmount == 0, "exists");
        require(cliff <= duration, "cliff>duration");
        require(amount > 0, "zero");

        schedules[id] = Schedule({
            start: start,
            cliff: cliff,
            duration: duration,
            totalAmount: amount,
            revoked: false,
            beneficiary: beneficiary
        });

        token.safeTransferFrom(msg.sender, address(this), amount);
        emit ScheduleCreated(id, beneficiary, amount);
    }

    /// @notice Release vested tokens to beneficiary
    function release(bytes32 id) external {
        Schedule storage s = schedules[id];
        require(s.totalAmount > 0, "none");
        require(!s.revoked, "revoked");
        require(msg.sender == s.beneficiary, "not beneficiary");

        uint256 now = block.timestamp;
        require(now >= s.start + s.cliff, "cliff");

        uint256 vested;
        if (now >= s.start + s.duration) {
            vested = s.totalAmount;
        } else {
            vested = (s.totalAmount * (now - s.start)) / s.duration;
        }

        uint256 releasable = vested - released[id];
        require(releasable > 0, "nothing");

        released[id] = vested;
        token.safeTransfer(s.beneficiary, releasable);
        emit Released(id, releasable);
    }

    /// @notice Revoke schedule, return unvested to creator
    function revoke(bytes32 id) external {
        Schedule storage s = schedules[id];
        require(s.totalAmount > 0, "none");
        require(!s.revoked, "revoked");
        require(msg.sender == s.beneficiary || msg.sender == getCreator(id), "unauthorized");

        s.revoked = true;
        uint256 unvested = s.totalAmount - released[id];
        if (unvested > 0) {
            token.safeTransfer(getCreator(id), unvested);
        }
        emit Revoked(id);
    }

    /// @notice Change beneficiary (only before cliff)
    function changeBeneficiary(bytes32 id, address newBeneficiary) external {
        Schedule storage s = schedules[id];
        require(s.totalAmount > 0, "none");
        require(!s.revoked, "revoked");
        require(block.timestamp < s.start + s.cliff, "past cliff");
        require(msg.sender == getCreator(id), "unauthorized");
        require(newBeneficiary != address(0), "zero");

        address old = s.beneficiary;
        s.beneficiary = newBeneficiary;
        emit BeneficiaryChanged(id, old, newBeneficiary);
    }

    /// @notice Get vested amount at timestamp
    function vestedAmount(bytes32 id, uint256 timestamp) external view returns (uint256) {
        Schedule storage s = schedules[id];
        if (s.totalAmount == 0 || s.revoked) return 0;
        if (timestamp < s.start + s.cliff) return 0;
        if (timestamp >= s.start + s.duration) return s.totalAmount;
        return (s.totalAmount * (timestamp - s.start)) / s.duration;
    }

    /// @notice Get releasable amount now
    function releasable(bytes32 id) external view returns (uint256) {
        return vestedAmount(id, block.timestamp) - released[id];
    }

    /// @dev Internal: track creator via separate mapping or events
    function getCreator(bytes32 id) internal view returns (address) {
        // In production, store creator in Schedule struct
        return msg.sender; // placeholder
    }
}
