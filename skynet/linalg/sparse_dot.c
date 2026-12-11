#include <stdint.h>

int64_t skynet_sparse_dot(const int32_t *idx_a, const int64_t *val_a, size_t na,
                          const int32_t *idx_b, const int64_t *val_b, size_t nb) {
    int64_t sum = 0;
    size_t i = 0, j = 0;
    while (i < na && j < nb) {
        if (idx_a[i] == idx_b[j]) { sum += val_a[i] * val_b[j]; i++; j++; }
        else if (idx_a[i] < idx_b[j]) i++;
        else j++;
    }
    return sum;
}
