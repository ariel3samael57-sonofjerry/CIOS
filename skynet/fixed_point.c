#include "fixed_point.h"

int32_t fp_add(int32_t a, int32_t b) {
    return a + b;
}

int32_t fp_sub(int32_t a, int32_t b) {
    return a - b;
}

int32_t fp_mul(int32_t a, int32_t b) {
    return (int64_t)a * b / 100;
}

int32_t fp_div(int32_t a, int32_t b) {
    return (int64_t)a * 100 / b;
}

int32_t fp_from_double(double d) {
    return (int32_t)(d * 100);
}

double fp_to_double(int32_t fp) {
    return (double)fp / 100;
}
#include <stdint.h>

typedef int64_t fixed_point;

fixed_point fp_add(fixed_point a, fixed_point b) {
    return a + b;
}

fixed_point fp_sub(fixed_point a, fixed_point b) {
    return a - b;
}

fixed_point fp_mul(fixed_point a, fixed_point b) {
    return (a * b) / 10000; // Assuming 4 decimal places
}

fixed_point fp_div(fixed_point a, fixed_point b) {
    if (b == 0) {
        return 0; // Handle division by zero
    }
    return (a * 10000) / b;
}

int main() {
    fixed_point a = 123456789;
    fixed_point b = 987654321;

    printf("Addition: %lld\n", fp_add(a, b));
    printf("Subtraction: %lld\n", fp_sub(a, b));
    printf("Multiplication: %lld\n", fp_mul(a, b));
    printf("Division: %lld\n", fp_div(a, b));

    return 0;
}
