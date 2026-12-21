// Simple vector dot product implementation for Skynet stdlib
// Computes sum_{i=0}^{n-1} a[i] * b[i]
// Returns 0 for n == 0.
// No overflow checks; assumes 64-bit signed integers.

#include <stddef.h>
#include <stdint.h>

int64_t dot_product(const int64_t *a, const int64_t *b, size_t n) {
    int64_t sum = 0;
    for (size_t i = 0; i < n; ++i) {
        sum += a[i] * b[i];
    }
    return sum;
}
