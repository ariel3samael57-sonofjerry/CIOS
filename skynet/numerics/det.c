#include <stddef.h>

double skynet_det2(const double m[2][2]) {
    return m[0][0] * m[1][1] - m[0][1] * m[1][0];
}

double skynet_det(double *m, int n) {
    /* TODO: full nxn impl */
    return 0.0;
}

int skynet_det2_test(void) {
    double m[2][2] = {{4.0, 3.0}, {2.0, 1.0}};
    return skynet_det2(m) == 4.0*1.0 - 3.0*2.0 ? 0 : 1;
}
