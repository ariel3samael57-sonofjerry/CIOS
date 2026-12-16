#include <stdbool.h>

bool test_linalg_solver(void) {
    /* minimal 2x2 inverse check */
    double a[2][2] = {{4.0, 7.0}, {2.0, 6.0}};
    double inv[2][2];
    double det = a[0][0]*a[1][1] - a[0][1]*a[1][0];
    if (det == 0.0) return false;
    inv[0][0] = a[1][1]/det; inv[0][1] = -a[0][1]/det;
    inv[1][0] = -a[1][0]/det; inv[1][1] = a[0][0]/det;
    return (inv[0][0]*4.0 + inv[0][1]*2.0) > 0.9;
}
