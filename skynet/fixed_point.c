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
