#include <stdio.h>

// Test vector for addition
void test_addition() {
    int a = 10;
    int b = 20;
    int expected = 30;
    int result = a + b;
    if (result == expected) {
        printf("Test passed: %d + %d = %d\n", a, b, result);
    } else {
        printf("Test failed: %d + %d != %d\n", a, b, result);
    }
}

// Test vector for subtraction
void test_subtraction() {
    int a = 20;
    int b = 10;
    int expected = 10;
    int result = a - b;
    if (result == expected) {
        printf("Test passed: %d - %d = %d\n", a, b, result);
    } else {
        printf("Test failed: %d - %d != %d\n", a, b, result);
    }
}

int main() {
    test_addition();
    test_subtraction();
    return 0;
}
