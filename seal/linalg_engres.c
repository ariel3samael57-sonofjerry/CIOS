#include <stdint.h>

double seal_det_2x2(const double m[4]) {
    return m[0]*m[3] - m[1]*m[2];
}

int seal_inv_2x2(const double m[4], double out[4]) {
    double d = seal_det_2x2(m);
    if (d == 0.0) return -1;
    double id = 1.0 / d;
    out[0] =  m[3] * id;
    out[1] = -m[1] * id;
    out[2] = -m[2] * id;
    out[3] =  m[0] * id;
    return 0;
}
