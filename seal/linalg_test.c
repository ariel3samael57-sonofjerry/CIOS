#include <stdint.h>

bool solve_linear_2x2(float a, float b, float c, float d, float y0, float y1, float* x0, float* x1) {
    float det = a*d - b*c;
    if (det == 0.0f) return false;
    *x0 = (d*y0 - b*y1) / det;
    *x1 = (a*y1 - c*y0) / det;
    return true;
}

int main(void) {
    float x0, x1;
    if (!solve_linear_2x2(2.0f, 1.0f, 1.0f, 1.0f, 3.0f, 2.0f, &x0, &x1)) return 1;
    return (x0 == 1.0f && x1 == 1.0f) ? 0 : 1;
}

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
