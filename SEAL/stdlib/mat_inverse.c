#include <stddef.h>

/* basic 2x2 inverse, paper only */
int mat_inverse2(double m[2][2], double r[2][2]) {
    double det = m[0][0]*m[1][1] - m[0][1]*m[1][0];
    if (det == 0.0) return 0;
    double id = 1.0 / det;
    r[0][0] =  m[1][1] * id;
    r[0][1] = -m[0][1] * id;
    r[1][0] = -m[1][0] * id;
    r[1][1] =  m[0][0] * id;
    return 1;
}
