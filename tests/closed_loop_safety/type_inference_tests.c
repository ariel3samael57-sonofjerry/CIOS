#include <stdio.h>
#include <stdlib.h>

// Function to check if type inference works under closed-loop safety constraints
void test_type_inference() {
    // Test case 1: Simple arithmetic operation
    int a = 5;
    int b = 3;
    int result = a + b;
    printf("Test Case 1 Result: %d\n", result);

    // Test case 2: Type promotion in mixed operations
    double d = 2.5;
    int e = 4;
    double sum = d + e;
    printf("Test Case 2 Result: %f\n", sum);

    // Test case 3: Pointer arithmetic
    int arr[5] = {1, 2, 3, 4, 5};
    int *ptr = arr;
    int value = *(ptr + 2);
    printf("Test Case 3 Result: %d\n", value);

    // Additional test cases can be added here
}

int main() {
    test_type_inference();
    return 0;
}
