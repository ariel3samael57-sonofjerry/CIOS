#include <stddef.h>

typedef struct { double v[4]; } mat2;

double seal_mat2_det(mat2 m) {
    return m.v[0]*m.v[3] - m.v[1]*m.v[2];
}

int seal_mat2_inv(mat2 m, mat2 *r) {
    double d = seal_mat2_det(m);
    if (d == 0.0) return 0;
    double id = 1.0 / d;
    r->v[0] =  m.v[3] * id;
    r->v[1] = -m.v[1] * id;
    r->v[2] = -m.v[2] * id;
    r->v[3] =  m.v[0] * id;
    return 1;
}
