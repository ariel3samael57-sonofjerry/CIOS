#include <stdio.h>
#include <stdint.h>

// Fixed-point arithmetic functions
int32_t fixed_add(int32_t a, int32_t b) {
    return a + b;
}

int32_t fixed_sub(int32_t a, int32_t b) {
    return a - b;
}

int32_t fixed_mul(int32_t a, int32_t b) {
    return (int32_t)((int64_t)a * b);
}

int32_t fixed_div(int32_t a, int32_t b) {
    if (b == 0) {
        printf("Error: Division by zero\n");
        return 0;
    }
    return (int32_t)((int64_t)a / b);
}

// Test cases
void run_tests() {
    printf("Running fixed-point arithmetic tests...\n");
    int32_t result = fixed_add(10, 20);
    if (result != 30) {
        printf("Test failed: fixed_add(10, 20) should be 30, got %d\n", result);
    } else {
        printf("Test passed: fixed_add(10, 20) = 30\n");
    }

    // Add more test cases as needed
}

int main() {
    run_tests();
    return 0;
}
