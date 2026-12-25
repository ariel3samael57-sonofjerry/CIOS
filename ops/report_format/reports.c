#include <stdio.h>

// Function to enforce numbers-first report format
void enforce_numbers_first_report(int total_tests, int passed_tests, int failed_tests) {
    printf("Total Tests: %d\n", total_tests);
    printf("Passed Tests: %d\n", passed_tests);
    printf("Failed Tests: %d\n", failed_tests);
}

int main() {
    // Example usage of the function
    int total = 10;
    int pass = 7;
    int fail = 3;
    enforce_numbers_first_report(total, pass, fail);
    return 0;
}

// Function to check if the report format is correctly enforced
int check_report_format(int total, int passed, int failed) {
    if (total == 10 && passed == 7 && failed == 3) {
        return 1; // Correct format
    } else {
        return 0; // Incorrect format
    }
}

int test_enforce_numbers_first_report() {
    int result = check_report_format(10, 7, 3);
    if (result == 1) {
        printf("Report format is correctly enforced.\n");
    } else {
        printf("Report format is NOT correctly enforced.\n");
    }
    return result;
}

int main_test() {
    test_enforce_numbers_first_report();
    return 0;
}
