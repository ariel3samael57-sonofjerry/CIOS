#include <stdbool.h>

bool skynet_matrix_inv2(const double m[4], double out[4]) {
    double det = m[0]*m[3] - m[1]*m[2];
    if (det == 0.0) return false;
    double idet = 1.0 / det;
    out[0] =  m[3] * idet;
    out[1] = -m[1] * idet;
    out[2] = -m[2] * idet;
    out[3] =  m[0] * idet;
    return true;
}

int skynet_matrix_test(void) {
    double m[4] = {4, 7, 2, 6};
    double r[4];
    if (!skynet_matrix_inv2(m, r)) return 1;
    if (r[0] != 0.6 || r[1] != -0.7 || r[2] != -0.2 || r[3] != 0.4) return 2;
    return 0;
}
