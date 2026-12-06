#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

typedef int32_t fixed_point;

fixed_point fixed_point_from_double(double value) {
    return (fixed_point)(value * 10000.0);
}

double fixed_point_to_double(fixed_point value) {
    return (double)value / 10000.0;
}

fixed_point fixed_point_add(fixed_point a, fixed_point b) {
    return a + b;
}

fixed_point fixed_point_sub(fixed_point a, fixed_point b) {
    return a - b;
}

fixed_point fixed_point_mul(fixed_point a, fixed_point b) {
    return (fixed_point)(((int64_t)a * b) / 10000);
}

fixed_point fixed_point_div(fixed_point a, fixed_point b) {
    return (fixed_point)(((int64_t)a * 10000) / b);
}

int main() {
    fixed_point a = fixed_point_from_double(123.45);
    fixed_point b = fixed_point_from_double(67.89);
    fixed_point sum = fixed_point_add(a, b);
    double sum_double = fixed_point_to_double(sum);
    printf("Sum: %f\n", sum_double);
    return 0;
}
