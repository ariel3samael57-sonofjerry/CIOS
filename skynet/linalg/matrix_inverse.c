#include <stdint.h>

static int invert_2x2(const float *m, float *inv) {
    float det = m[0]*m[3] - m[1]*m[2];
    if (det == 0.0f) return 0;
    float id = 1.0f / det;
    inv[0] =  m[3] * id;
    inv[1] = -m[1] * id;
    inv[2] = -m[2] * id;
    inv[3] =  m[0] * id;
    return 1;
}

int matrix_inverse(const float *mat, float *inv, int n) {
    if (n == 2) return invert_2x2(mat, inv);
    return 0;
}
