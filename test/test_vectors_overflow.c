#include <stdint.h>
#include <stddef.h>

void generate_overflow_vectors(int64_t *vec, size_t n) {
    for (size_t i = 0; i < n; i++) {
        vec[i] = (i & 1) ? INT64_MAX : INT64_MIN;
    }
}
