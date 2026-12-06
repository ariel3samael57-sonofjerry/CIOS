#include <stdio.h>
#include <stdlib.h>

// Function to add two integers
int add(int a, int b) {
    return a + b;
}

// Function to multiply two floats
float multiply(float a, float b) {
    return a * b;
}

// Generic function to perform addition or multiplication based on type
void perform_operation(void* a, void* b, void* result, char operation) {
    if (operation == 'a') {
        *(int*)result = add(*(int*)a, *(int*)b);
    } else if (operation == 'm') {
        *(float*)result = multiply(*(float*)a, *(float*)b);
    }
}

int main() {
    int int_a = 5, int_b = 3, int_result;
    float float_a = 2.5, float_b = 4.0, float_result;

    perform_operation(&int_a, &int_b, &int_result, 'a');
    printf("Integers added: %d\n", int_result);

    perform_operation(&float_a, &float_b, &float_result, 'm');
    printf("Floats multiplied: %f\n", float_result);

    return 0;
}
