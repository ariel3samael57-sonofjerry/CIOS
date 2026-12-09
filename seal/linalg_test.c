#include <stdint.h>

static int64_t dot(const int64_t *a, const int64_t *b, int n) {
    int64_t s = 0;
    for (int i = 0; i < n; i++) s += a[i] * b[i];
    return s;
}

int test_dot(void) {
    int64_t a[3] = {1, 2, 3};
    int64_t b[3] = {4, 5, 6};
    return dot(a, b, 3) == 32;
}
