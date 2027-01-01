// SPDX-License-Identifier: MIT
// Simple Solidity vesting contract generator.
// Generates a basic token vesting contract with a cliff and linear release.

#include <stdlib.h>
#include <stdio.h>
#include <inttypes.h>

// Generate a Solidity contract for token vesting.
// Parameters:
//   token       - ERC20 token contract address (as string, e.g., "0xABC...")
//   beneficiary - address receiving vested tokens
//   start       - UNIX timestamp when vesting starts
//   cliff       - seconds after start before any tokens are released
//   duration    - total vesting duration in seconds
//   amount      - total token amount to vest (as integer, assumes token decimals handled off-chain)
// Returns a heap-allocated C string containing the Solidity source.
char* generate_vesting_contract(const char* token,
                                const char* beneficiary,
                                uint64_t start,
                                uint64_t cliff,
                                uint64_t duration,
                                uint64_t amount)
{
    const char* template =
        "pragma solidity ^0.8.0;\n"
        "\n"
        "interface IERC20 {\n"
        "    function transfer(address to, uint256 value) external returns (bool);\n"
        "}\n"
        "\n"
        "contract TokenVesting {\n"
        "    address public immutable token;\n"
        "    address public immutable beneficiary;\n"
        "    uint256 public immutable start;\n"
        "    uint256 public immutable cliff;\n"
        "    uint256 public immutable duration;\n"
        "    uint256 public immutable amount;\n"
        "    uint256 public released;\n"
        "\n"
        "    constructor(address _token, address _beneficiary, uint256 _start, uint256 _cliff, uint256 _duration, uint256 _amount) {\n"
        "        require(_beneficiary != address(0), \"Beneficiary zero\");\n"
        "        require(_duration > 0, \"Duration zero\");\n"
        "        token = _token;\n"
        "        beneficiary = _beneficiary;\n"
        "        start = _start;\n"
        "        cliff = _start + _cliff;\n"
        "        duration = _duration;\n"
        "        amount = _amount;\n"
        "    }\n"
        "\n"
        "    function releasableAmount() public view returns (uint256) {\n"
        "        if (block.timestamp < cliff) {\n"
        "            return 0;\n"
        "        } else if (block.timestamp >= start + duration) {\n"
        "            return amount - released;\n"
        "        } else {\n"
        "            uint256 vested = (amount * (block.timestamp - start)) / duration;\n"
        "            return vested - released;\n"
        "        }\n"
        "    }\n"
        "\n"
        "    function release() public {\n"
        "        uint256 amountToRelease = releasableAmount();\n"
        "        require(amountToRelease > 0, \"No tokens to release\");\n"
        "        released += amountToRelease;\n"
        "        IERC20(token).transfer(beneficiary, amountToRelease);\n"
        "    }\n"
        "}\n";

    // Estimate needed size: template length + numbers + addresses + null terminator.
    size_t needed = 1024 + strlen(token) + strlen(beneficiary) + 200;
    char* out = (char*)malloc(needed);
    if (!out) return NULL;

    // Insert constructor arguments into the template via a simple wrapper contract.
    // We'll generate a contract that inherits the above and passes parameters.
    const char* wrapper_template =
        "contract DeployedVesting is TokenVesting {\n"
        "    constructor() TokenVesting(%s, %s, %\" PRIu64 \", %\" PRIu64 \", %\" PRIu64 \", %\" PRIu64 \") {}\n"
        "}\n";

    // Build the final source.
    int written = snprintf(out, needed, "%s\n%s", template, wrapper_template,
                           token, beneficiary, start, cliff, duration, amount);
    if (written < 0 || (size_t)written >= needed) {
        // fallback: just return the base template if formatting fails.
        snprintf(out, needed, "%s", template);
    }
    return out;
}

// End of file.
