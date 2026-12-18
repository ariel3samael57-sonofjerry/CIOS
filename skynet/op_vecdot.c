#include "skynet.h"

static int vec_dot(const int *a, const int *b, size_t n) {
    int s = 0;
    for (size_t i = 0; i < n; i++) s += a[i] * b[i];
    return s;
}
