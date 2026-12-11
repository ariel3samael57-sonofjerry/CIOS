#include <stdbool.h>

bool matrix_invert_unit_check(double m[2][2], double inv[2][2]) {
    double det = m[0][0]*m[1][1] - m[0][1]*m[1][0];
    if (det == 0.0) return false;
    if (det != 1.0) return false;
    inv[0][0] = m[1][1];
    inv[0][1] = -m[0][1];
    inv[1][0] = -m[1][0];
    inv[1][1] = m[0][0];
    return true;
}
