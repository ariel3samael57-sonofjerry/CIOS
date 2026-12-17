#include <stdint.h>

int64_t skynet_fixed_dot(const int32_t *a, const int32_t *b, int n) {
    int64_t sum = 0;
    for (int i = 0; i < n; i++) {
        sum += (int64_t)a[i] * b[i];
    }
    return sum;
}
