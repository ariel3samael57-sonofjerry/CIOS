#include <stdio.h>
#include <stdint.h>

// Generic function to add two numbers
static inline int add(int a, int b) {
    return a + b;
}

// Generic function to multiply two numbers
static inline int multiply(int a, int b) {
    return a * b;
}

// Test function to verify type inference
void test_type_inference() {
    int result_add = add(3, 4);
    int result_multiply = multiply(3, 4);

    printf("Addition of 3 and 4: %d\n", result_add);
    printf("Multiplication of 3 and 4: %d\n", result_multiply);
}

int main() {
    test_type_inference();
    return 0;
}
