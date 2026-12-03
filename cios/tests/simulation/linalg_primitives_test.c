#include <stdio.h>
#include <stdlib.h>
#include "linalg.h"

void test_addition() {
    float a[4] = {1.0, 2.0, 3.0, 4.0};
    float b[4] = {5.0, 6.0, 7.0, 8.0};
    float result[4];
    add_vectors(a, b, result);
    for (int i = 0; i < 4; i++) {
        if (result[i] != a[i] + b[i]) {
            printf("Test failed at index %d\n", i);
            exit(1);
        }
    }
    printf("Addition test passed\n");
}

void test_multiplication() {
    float a[4] = {1.0, 2.0, 3.0, 4.0};
    float scalar = 2.0;
    float result[4];
    multiply_vector_by_scalar(a, scalar, result);
    for (int i = 0; i < 4; i++) {
        if (result[i] != a[i] * scalar) {
            printf("Test failed at index %d\n", i);
            exit(1);
        }
    }
    printf("Multiplication test passed\n");
}

int main() {
    test_addition();
    test_multiplication();
    return 0;
}
