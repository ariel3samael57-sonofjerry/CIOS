#include <stdio.h>
#include <stdlib.h>
#include "ai_lang_type_checker.h"

void test_ai_lang_type_checker() {
    // Mock data for testing
    char* contract_code = "contract TestContract { uint256 public balance; }";

    // Call the type checker function
    int result = ai_lang_type_checker(contract_code);

    // Check if the result is as expected
    if (result == 0) {
        printf("Test passed: Contract code is valid.\n");
    } else {
        printf("Test failed: Contract code contains errors.\n");
    }
}

int main() {
    test_ai_lang_type_checker();
    return 0;
}
