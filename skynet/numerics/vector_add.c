#include <stdint.h>

int skynet_vec_add_i32(const int32_t *a, const int32_t *b, int32_t *c, size_t n) {
    for (size_t i = 0; i < n; i++) {
        int64_t sum = (int64_t)a[i] + b[i];
        if (sum > INT32_MAX || sum < INT32_MIN) return 0;
        c[i] = (int32_t)sum;
    }
    return 1;
}
