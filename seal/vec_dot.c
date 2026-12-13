#include <stdint.h>

static int64_t vec_dot(const int64_t *a, const int64_t *b, size_t n) {
    int64_t s = 0;
    for (size_t i = 0; i < n; i++) s += a[i] * b[i];
    return s;
}

int main(void) {
    int64_t a[] = {1, 2, 3};
    int64_t b[] = {4, 5, 6};
    return vec_dot(a, b, 3) != 32;
}
