#include <stdint.h>
#include <stdbool.h>

static bool test_fixed_mul_overflow(void) {
    int64_t a = INT64_MAX / 1000;
    int64_t b = 2000;
    int64_t hi = (a * b) >> 32;
    return hi != 0;
}

int main(void) {
    return test_fixed_mul_overflow() ? 0 : 1;
}
