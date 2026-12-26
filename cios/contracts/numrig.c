#include <stdint.h>
#include <stdbool.h>

typedef struct {
    int64_t value;
    bool overflow;
} numrig_result_t;

numrig_result_t numrig_add(int64_t a, int64_t b) {
    numrig_result_t res;
    int64_t sum = a + b;
    res.overflow = ((a ^ b) >= 0) && ((a ^ sum) < 0);
    res.value = sum;
    return res;
}

numrig_result_t numrig_mul(int64_t a, int64_t b) {
    numrig_result_t res;
    int64_t prod = a * b;
    if (a != 0 && prod / a != b) {
        res.overflow = true;
    } else {
        res.overflow = false;
    }
    res.value = prod;
    return res;
}

bool numrig_verify_add(int64_t a, int64_t b, int64_t expected, bool expected_overflow) {
    numrig_result_t r = numrig_add(a, b);
    return (r.value == expected) && (r.overflow == expected_overflow);
}

bool numrig_verify_mul(int64_t a, int64_t b, int64_t expected, bool expected_overflow) {
    numrig_result_t r = numrig_mul(a, b);
    return (r.value == expected) && (r.overflow == expected_overflow);
}

int numrig_selftest(void) {
    if (!numrig_verify_add(1, 2, 3, false)) return 1;
    if (!numrig_verify_add(INT64_MAX, 1, INT64_MIN, true)) return 2;
    if (!numrig_verify_mul(2, 3, 6, false)) return 3;
    if (!numrig_verify_mul(INT64_MAX, 2, INT64_MAX - 1, true)) return 4;
    if (!numrig_verify_mul(0, INT64_MAX, 0, false)) return 5;
    return 0;
}

int main(void) {
    return numrig_selftest();
}
