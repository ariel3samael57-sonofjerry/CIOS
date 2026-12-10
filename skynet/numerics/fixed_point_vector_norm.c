#include <stdint.h>

int32_t fp_vec_norm(const int32_t *v, int n, int shift) {
    int64_t sum = 0;
    for (int i = 0; i < n; i++) sum += (int64_t)v[i] * v[i];
    int32_t res = (int32_t)(sum >> shift);
    return res;
}
