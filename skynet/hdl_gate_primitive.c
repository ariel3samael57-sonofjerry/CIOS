/*
 * Minimal HDL Gate Primitive Example in Skynet
 *
 * This is a placeholder implementation for demonstration purposes.
 */

#include <stdio.h>
#include <stdlib.h>

// Define a simple AND gate
int and_gate(int a, int b) {
    return a && b;
}

// Define a simple OR gate
int or_gate(int a, int b) {
    return a || b;
}

// Define a simple NOT gate
int not_gate(int a) {
    return !a;
}

// Main function to demonstrate the gates
int main() {
    printf("AND(1, 1) = %d\n", and_gate(1, 1));
    printf("AND(1, 0) = %d\n", and_gate(1, 0));
    printf("OR(1, 1) = %d\n", or_gate(1, 1));
    printf("OR(1, 0) = %d\n", or_gate(1, 0));
    printf("NOT(1) = %d\n", not_gate(1));
    printf("NOT(0) = %d\n", not_gate(0));
    return 0;
}
