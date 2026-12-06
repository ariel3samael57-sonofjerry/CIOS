#include <stdio.h>
#include <string.h>

// Test vector for vesting contract generation
void test_vesting_contract() {
    // Input parameters
    char* beneficiary = "0x1234567890abcdef";
    int cliffPeriod = 30;
    int duration = 180;
    double amount = 1000.0;

    // Expected output
    char* expectedOutput = "contract VestingContract { ... }";

    // Generate vesting contract using AI Lang Solidity generator
    char* generatedOutput = generateVestingContract(beneficiary, cliffPeriod, duration, amount);

    // Check if the generated output matches the expected output
    if (strcmp(generatedOutput, expectedOutput) == 0) {
        printf("Test passed.\n");
    } else {
        printf("Test failed.\n");
    }
}

int main() {
    test_vesting_contract();
    return 0;
}
