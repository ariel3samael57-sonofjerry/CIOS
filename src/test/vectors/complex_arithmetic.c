/*
 * Copyright (c) 2023 Your Company Name
 *
 * SPDX-License-Identifier: MIT
 */

#include <stdio.h>
#include <stdlib.h>
#include "complex.h"

void test_complex_addition() {
    Complex c1 = {3.0, 2.0};
    Complex c2 = {1.0, 7.0};
    Complex result = complex_add(c1, c2);
    printf("Result of addition: (%f, %f)\n", result.real, result.imag);
}

void test_complex_multiplication() {
    Complex c1 = {3.0, 2.0};
    Complex c2 = {1.0, 7.0};
    Complex result = complex_multiply(c1, c2);
    printf("Result of multiplication: (%f, %f)\n", result.real, result.imag);
}

int main() {
    test_complex_addition();
    test_complex_multiplication();
    return 0;
}
