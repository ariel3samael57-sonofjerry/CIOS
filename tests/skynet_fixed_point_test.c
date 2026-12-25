#include <stdio.h>
#include <stdint.h>

// Define fixed-point type and operations here
typedef int32_t fixed_point;

fixed_point fixed_add(fixed_point a, fixed_point b) {
    return a + b;
}

fixed_point fixed_subtract(fixed_point a, fixed_point b) {
    return a - b;
}

fixed_point fixed_multiply(fixed_point a, fixed_point b) {
    return (fixed_point)((int64_t)a * b / 100);
}

fixed_point fixed_divide(fixed_point a, fixed_point b) {
    return (fixed_point)((int64_t)a * 100 / b);
}

void run_tests() {
    printf("Running fixed-point arithmetic tests...\n");
    fixed_point a = 100;
    fixed_point b = 50;

    fixed_point sum = fixed_add(a, b);
    fixed_point difference = fixed_subtract(a, b);
    fixed_point product = fixed_multiply(a, b);
    fixed_point quotient = fixed_divide(a, b);

    printf("Sum: %d\n", sum);
    printf("Difference: %d\n", difference);
    printf("Product: %d\n", product);
    printf("Quotient: %d\n", quotient);
}

int main() {
    run_tests();
    return 0;
}
